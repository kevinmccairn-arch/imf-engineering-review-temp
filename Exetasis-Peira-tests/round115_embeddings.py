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
rev="10469e49ef91e025da3dfe67cdaa96d4cf0e6fab"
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
Y=encode(texts).astype(np.float32).astype(float)
mu=Y[:160].mean(0)
P=np.linalg.svd(Y[:160]-mu,full_matrices=False)[2].T
docs=Y[160:].astype(np.float32)
P=P.astype(np.float32)
def ranks(Q,D):
    scores=Q@D.T
    return 1+(scores>scores.diagonal()[:,None]).sum(1)
def stats(r):
    return (int(sum(r==1)),r.mean(),(1/r).mean())
# Signed 4-bit codes [-7,7], two per byte, symmetric per-row scale.
scale=(np.max(abs(docs),axis=1,keepdims=True)/7).astype(np.float16)
codes=(np.rint(docs/scale).clip(-7,7)+7).astype(np.uint8)
packed=codes[:,::2] | (codes[:,1::2]<<4)
decoded=np.empty_like(codes)
decoded[:,::2]=packed&15
decoded[:,1::2]=packed>>4
assert np.array_equal(codes,decoded)
D4=(decoded.astype(np.float32)-7)*scale
for frac in (.6,.3,.9):
    X=encode([t[:int(frac*len(t))] for t in texts[160:]]).astype(np.float32)
    ref=ranks(X,docs)
    print("prefix",frac,"top1, mean rank, MRR | vector plus projection bytes | top1 wins/losses vs full precision")
    for d,bits in [(32,32),(128,8),(64,32),(384,8),(384,32),(384,4)]:
        if d==384:
            q,y=X,docs
            cost=0
        else:
            W=P[:,:d]
            q,y=unit(X@W),unit(docs@W)
            cost=W.astype(np.float32).nbytes
        if bits==8:
            packed8=np.rint(y*127).clip(-127,127).astype(np.int8)
            cost+=packed8.nbytes
            out=packed8.astype(np.float32)/127
        elif bits==4:
            cost+=packed.nbytes+scale.nbytes
            out=D4
        else:
            cost+=y.astype(np.float32).nbytes
            out=y
        r=ranks(q,out)
        ren=ranks(q,unit(out))
        print(d,bits,"raw/normalized hits",sum(r==1),sum(ren==1),"bytes",cost,"normalized wins/losses",sum((ren==1)&(ref!=1)),sum((ren!=1)&(ref==1)))
    # Restore original angular precision using a second-stage FP32 shortlist.
    sims=X@unit(D4).T
    order=np.argsort(-sims,axis=1)
    exact=X@docs.T
    best=exact.argmax(1)
    for k in [1,2,4,8]:
        shortlist=order[:,:k]
        final=shortlist[np.arange(len(X)),np.take_along_axis(exact,shortlist,axis=1).argmax(1)]
        print("shortlist, FP32 winner present, reranked gold hits",k,sum(final==best),sum(final==np.arange(len(X))))
