"""Reconstructed probes from the reviews. Use upstream 87b9b9b on PYTHONPATH."""
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile

import numpy as np
import torch
import exetasis_cli as cli
import exetasis_view as viewer
import generator_probe as gp
from research_round4 import SymplecticCayleyClutch, _clutch_exact_sv


def provenance():
    keys = []
    for a in (1e-9, 2e-8):
        r = gp.probe_generator(np.array([[0., a], [0., 0.]]), use_cuda=False)
        keys.append(r["invariant_key_sha256"])
        print("Upper right", a, r["gates"]["G_neg_flipped_dt"]["outcome"])
    print("Same invariant key", keys[0] == keys[1])
    m = np.array([[0, 1j], [-1j, 0]])
    C = gp.cayley_exact(m, .1)
    print("Complex gate", gp.probe_generator(m, .1, use_cuda=False)["gates"]["G_orth"]["outcome"],
          "transpose residual", np.max(abs(C.T @ C - np.eye(2))))
    try:
        gp.probe_generator(-2*np.eye(2), dt=1., use_cuda=False)
    except np.linalg.LinAlgError as exc:
        print("Reverse-step failure", exc)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        previous = Path.cwd()
        try:
            os.chdir(Path(viewer.__file__).parent)
            with contextlib.redirect_stdout(io.StringIO()):
                for dt in (".01", ".02"):
                    cli.main(["--builtin","J_so12","--no-cuda","--dt",dt,
                              "--json-out",str(p/"run.json"),"--append-ledger",str(p/"ledger.csv")])
                if Path("runs_v3/A5_pole_sweep/pole_sweep.csv").exists():
                    viewer.main(["--source","pole","--view","6d","--out-dir",td])
        finally:
            os.chdir(previous)
        if (p/"view_pole_6d.svg").exists():
            b = (p/"view_pole_6d.svg").read_bytes()
            expected = json.loads((p/"view_pole_6d.json").read_text())["svg_sha256"]
            print("SVG hash matches raw / normalized", hashlib.sha256(b).hexdigest()==expected,
                  hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()==expected)
        with (p/"ledger.csv").open() as f:
            rows = list(csv.DictReader(f))
        print("Broken references", sum(hashlib.sha256(Path(r["artifact"]).read_bytes()).hexdigest()
                                        != r["artifact_sha256"] for r in rows), "of", len(rows))


def modes():
    s = np.geomspace(1,1000,6)
    s[3] = s[2]+1e-6
    rng = np.random.default_rng(18)
    shares = []
    for _ in range(20):
        p,q = rng.normal(size=(2,100000,6))
        E = p*p+q*q*s
        shares.append(E[:,-1]/E.sum(1))
    print("Ratio of means / mean fraction / median fraction",1001/(s+1).sum(),np.mean(shares),np.median(shares))
    Q = np.linalg.qr(np.random.default_rng(20260401).normal(size=(6,6)))[0]
    p,q = np.random.default_rng(7).normal(size=(2,6))@Q
    w = np.sqrt(s)
    x = .05*w
    def end(t):
        a,b = np.cos(200*t),np.sin(200*t)
        return np.r_[Q@(p*a-q*b*w),Q@(q*a+p*b/w)]
    for t in (2*np.arctan(x/2),2*np.arctan(w/w[-1]*np.tan(x[-1]/2)),2*np.arctan2(x/2,1-x*x/12)):
        print("Endpoint error / lowest frequency ratio",max(abs(end(t)-end(x))),t[0]/x[0])
    x = np.linspace(.05,.05*np.sqrt(1000),200001)
    for a,b in [(0,0),(.1,-1/120),(.1006378486537627,-.008695105220393634)]:
        print("Max relative frequency error (%)",100*np.max(abs(2*np.arctan2(x/2+b*x**3,1-a*x*x)/x-1)))
    s = np.geomspace(1,1e5,6)
    s[3] = s[2]+1e-6
    K = (Q*s)@Q.T
    def energy(p,q):
        return (p@p+q@K@q)/2+sum(q**4)/4
    for x in (3.16,10,100):
        h = x/np.sqrt(1e5)
        p,q = np.split(np.random.default_rng(42).normal(size=12),2)
        initial = energy(p,q)
        worst = 0
        for _ in range(round(10/h)):
            p -= h/2*q**3
            v = np.linalg.solve(np.eye(6)+h*h/4*K,p-h/2*K@q)
            p,q = 2*v-p,q+h*v
            p -= h/2*q**3
            worst = max(worst,abs(energy(p,q)/initial-1))
        print("Stiffness-scaled step / energy error / frequency ratio",x,worst,2*np.arctan(x/2)/x)


def geometry():
    torch.manual_seed(42)
    cell = SymplecticCayleyClutch(8,4,dt=.1,dt_max=.5,tau=.25,per_token_gate=True).double()
    def step(z):
        return torch.cat(cell(z[:8][None],z[8:][None])[:2],-1)[0]
    for scale in (0,1):
        z = torch.randn(12,dtype=torch.double)
        z[:8] *= scale
        J = torch.autograd.functional.jacobian(step,z)
        high,_ = _clutch_exact_sv(cell,z[:8][None],z[8:][None])
        ref = torch.linalg.svdvals(J)[0].item()
        print("High-block scale / monitor / autograd / ratio",scale,high.item(),ref,high.item()/ref)
        print("Signal singular values",torch.linalg.svdvals(J[:,8:]).tolist())
    torch.manual_seed(42)
    q = torch.randn(6,dtype=torch.double)
    m = torch.randn(6,6,dtype=torch.double)
    for smooth in (False,True):
        def potential(p):
            d = ((p@p+.01)*(q@q+.01)).sqrt() if smooth else p.norm()*q.norm()+1e-6
            return torch.sigmoid(2*(p@q)/d)*(p@m@q)
        H = torch.autograd.functional.hessian(potential,torch.zeros_like(q))
        print("Smoothed / finite Hessian entries",smooth,int(H.isfinite().sum()))


if __name__ == "__main__":
    provenance()
    modes()
    geometry()
