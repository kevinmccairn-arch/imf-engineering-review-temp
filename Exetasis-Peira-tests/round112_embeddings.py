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
rev="61e9ba7861108f538177e88cb60ede904c9d5d58"
def git(*args):
    return subprocess.check_output(["git","-C",sys.argv[1],*args]).decode()
seen={}
for file in sorted(git("ls-tree","-r","--name-only",rev,"--","docs").splitlines()):
    if not Path(file).match("docs/research-round*.md"): continue
    for block in git("show",rev+":"+file).split("\n\n"):
        t=" ".join(block.strip().split())
        if 90<=len(t)<=500: seen.setdefault(t,file)
    if len(seen)>=256: break
texts=list(seen)[:256]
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
full=encode(texts)
trunc=encode([t[:int(.6*len(t))] for t in texts])
print("384D cosine",np.mean((full*trunc).sum(1)))
for split in [128,next(i for i in range(128,256) if seen[texts[i]]!=seen[texts[127]])]:
    print("fit/eval",split,256-split)
    F=full[:split]
    P=np.linalg.svd(F-F.mean(0),full_matrices=False)[2][:32].T
    X,Y=unit(trunc@P),unit(full@P)
    D=np.linalg.lstsq(X[:split],Y[:split],rcond=None)[0]
    x,y=X[split:],Y[split:]
    for label,p in [("original",x),("shrink",.7*x),("adapter",unit(x@D)),("original384",trunc[split:])]:
        truth=y if p.shape[1]==32 else full[split:]
        sims=unit(p)@truth.T
        ranks=1+(sims>sims.diagonal()[:,None]).sum(1)
        print(label,"squared L2, cosine, rank, top1",((p-truth)**2).sum(1).mean(),sims.diagonal().mean(),ranks.mean(),(ranks==1).sum())
        if label=="original": orig=ranks
        if label=="adapter": print("rank improved/worse",sum(ranks<orig),sum(ranks>orig))
