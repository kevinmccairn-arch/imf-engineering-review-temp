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
rev="1aa73c39b7ad7f467ccc49e2448dd4f936825585"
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
texts=[t for t,f in seen.items() if f not in fit]
print("candidate paragraphs",len(texts))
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
docs=encode(texts).astype(np.float32)
scale=(np.max(abs(docs),axis=1,keepdims=True)/7).astype(np.float16)
codes=(np.rint(docs/scale).clip(-7,7)+7).astype(np.uint8)
packed=codes[:,::2] | (codes[:,1::2]<<4)
decoded=np.empty_like(codes)
decoded[:,::2]=packed&15
decoded[:,1::2]=packed>>4
assert np.array_equal(codes,decoded)
D4=(decoded.astype(np.float32)-7)*scale
for frac in (.3,.6,.9):
    X=encode([t[:int(frac*len(t))] for t in texts[:160]]).astype(np.float32)
    exact=X@docs.T
    coarse=X@unit(D4).T
    best=exact.argmax(1)
    target=np.arange(len(X))
    print("prefix, FP32 gold",frac,sum(best==target))
    idx=np.argsort(-coarse,axis=1)
    for k in [1,2,4,8]:
        print("fixed K, agreement",k,np.sum(np.any(idx[:,:k]==best[:,None],axis=1)))
    def check(name,U):
        counts=np.zeros(len(X),int)
        out=np.full(len(X),-1)
        for i in range(len(X)):
            mx=-np.inf
            for j in np.argsort(-U[i]):
                if U[i,j]<mx: break
                counts[i]+=1
                value=X[i]@docs[j]
                if value>mx or (value==mx and j<out[i]):
                    mx=value
                    out[i]=j
        print(name,"agreement, gold, total, mean, p95, max, bound violations",sum(out==best),sum(out==target),counts.sum(),counts.mean(),np.percentile(counts,95),counts.max(),np.sum(U<exact))
    err=np.nextafter(np.linalg.norm(docs-unit(D4),axis=1),np.float32(np.inf))
    check("Cauchy",coarse+err)
    # Directional cap for FP32 document dot products, with nonunit queries.
    z=unit(D4).astype(float)
    z/=np.linalg.norm(z,axis=1,keepdims=True)
    c=(docs*z).sum(1)
    residual=np.linalg.norm(docs-c[:,None]*z,axis=1)
    s=X.astype(float)@z.T
    q2=(X.astype(float)**2).sum(1)[:,None]
    cap=s*c+residual*np.sqrt(np.maximum(0,q2-s*s))
    # Conservative pilot cushion for 384-term float32 reference dot products.
    check("directional",cap+5e-5)
