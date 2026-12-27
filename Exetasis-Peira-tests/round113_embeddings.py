"""Run with checkout and local MiniLM model directory as arguments.
Use tokenizer.json and onnx/model.onnx (saved as model.onnx) from
sentence-transformers/all-MiniLM-L6-v2 at 1110a243fdf4706b3f48f1d95db1a4f5529b4d41.
Requires numpy, onnxruntime and tokenizers==0.21.4.
"""
import numpy as np,sys,subprocess
from pathlib import Path
import onnxruntime as ort
from tokenizers import Tokenizer
base=Path(sys.argv[2])
rev="ced11a0a21fb65571ea9929a4f96c2c40f8653de"
def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args]).decode()
seen={}
for file in sorted(git("ls-tree","-r","--name-only",rev,"--","docs").splitlines()):
    if not Path(file).match("docs/research-round*.md"): continue
    for block in git("show",rev+":"+file).split("\n\n"):
        t=" ".join(block.strip().split())
        if 90<=len(t)<=500: seen.setdefault(t,file)
reports=sorted(set(seen.values()))
fit=set(reports[:len(reports)//2])
texts=[t for t,f in seen.items() if f in fit][:160]+[t for t,f in seen.items() if f not in fit][:160]
print("fit and evaluation reports",*[len(set(seen[t] for t in group)) for group in (texts[:160],texts[160:])])
tok=Tokenizer.from_file(str(base/"tokenizer.json"))
tok.enable_truncation(max_length=256)
tok.enable_padding()
op=ort.SessionOptions()
op.intra_op_num_threads=3
session=ort.InferenceSession(str(base/"model.onnx"),op,providers=["CPUExecutionProvider"])
def unit(x):
    return x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-8)
def encode(texts):
    chunks=[]
    for i in range(0,len(texts),32):
        data=tok.encode_batch(texts[i:i+32])
        ids=np.array([t.ids for t in data],dtype=np.int64)
        mask=np.array([t.attention_mask for t in data],dtype=np.int64)
        tokens=session.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
        chunks.append(unit((tokens*mask[:,:,None]).sum(1)/mask.sum(1,keepdims=True)))
    return np.vstack(chunks)
Y=encode(texts)
X=encode([t[:int(.6*len(t))] for t in texts])
mu=Y[:160].mean(0)
P=np.linalg.svd(Y[:160]-mu,full_matrices=False)[2].T
def report(label,Q,D):
    sim=unit(Q)@unit(D).T
    rk=1+(sim>sim.diagonal()[:,None]).sum(1)
    print(label,"top1, mean rank, MRR",sum(rk==1),rk.mean(),(1/rk).mean())
for d in (16,32,64,128):
    proj=P[:,:d]
    q,y=unit(X@proj),unit(Y@proj)
    A=np.linalg.lstsq(q[:160],y[:160],rcond=None)[0]
    report((d,"original"),q[160:],y[160:])
    report((d,"adapter"),q[160:]@A,y[160:])
    report((d,"centered"),(X[160:]-mu)@proj,(Y[160:]-mu)@proj)
    report((d,"int8 index"),q[160:],np.rint(127*y[160:]).astype(np.int8).astype(float))
report("384D",X[160:],Y[160:])
report("384D int8 index",X[160:],np.rint(127*Y[160:]).astype(np.int8).astype(float))
