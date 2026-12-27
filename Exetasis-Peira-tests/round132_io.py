"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="486acb3d560a21fbedd4356b3963d61ef6f6dde1"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round132_part3.py','research_round124.py','research_round132.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    src=(Path(td)/'research_round132_part3.py').read_text(encoding='utf8')
    (Path(td)/'research_round132_part3.py').write_text(src.replace('import resource\n',''),encoding='utf8')
    sys.path.insert(0,td)
    import research_round132 as r


    import research_round132_part3 as p, inspect
    import ctypes as c, time
    from ctypes import wintypes as w
    # Reuse the exact upstream corpus, queries, INT4 shortlist and FP32 oracle.
    src=inspect.getsource(p.run_6b_memmap_fadvise_study).split('    results:')[0]
    exec(src+'    return D,Q,cand_id,cand_sc,fp32_top1\n',vars(p))
    D,Q,idx,scores,oracle=p.run_6b_memmap_fadvise_study()
    k=c.WinDLL('kernel32',use_last_error=True)
    def bind(name,t,*args):
        f=getattr(k,name)
        f.argtypes=args
        f.restype=t
        return f
    open_file=bind('CreateFileW',w.HANDLE,w.LPCWSTR,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,w.DWORD,w.HANDLE)
    seek=bind('SetFilePointerEx',w.BOOL,w.HANDLE,c.c_longlong,c.c_void_p,w.DWORD)
    read=bind('ReadFile',w.BOOL,w.HANDLE,c.c_void_p,w.DWORD,c.POINTER(w.DWORD),c.c_void_p)
    close=bind('CloseHandle',w.BOOL,w.HANDLE)
    def check(ok):
        if not ok: raise c.WinError(c.get_last_error())
    file=Path(td)/'data.bin'
    D.tofile(file)
    stride=D.strides[0]
    page=4096
    assert file.stat().st_size%page==0
    raw=np.empty(3*page,np.uint8)
    buf=raw[(-raw.ctypes.data)%page:][:2*page]
    mm=np.memmap(file,mode='r',dtype=np.float32,shape=D.shape)
    h=open_file(str(file),0x80000000,1,None,3,0x20000000,None) # FILE_FLAG_NO_BUFFERING
    check(h!=c.c_void_p(-1).value)
    try:
        out=np.empty((32,384),np.float32)
        got=w.DWORD()
        for mode in ('mapped','unbuffered'):
            hist=[[] for _ in range(3)]
            for i,q in enumerate(Q):
                for pol in np.roll(np.arange(3),i%3):
                    start=time.perf_counter()
                    n=[16,32,32 if scores[i,0]-scores[i,15]<.05 else 16][pol]
                    rows=idx[i,:n]
                    size=0
                    if mode=='mapped':
                        vals=mm[rows]
                    else:
                        for j,row in enumerate(rows):
                            pos=int(row)*stride
                            offset=pos%page
                            amount=page if offset+stride<=page else 2*page
                            check(seek(h,pos-offset,None,0))
                            check(read(h,buf.ctypes.data,amount,c.byref(got),None))
                            assert got.value==amount
                            size+=got.value
                            out[j]=buf[offset:offset+stride].view(np.float32)
                        vals=out[:n]
                    winner=rows[np.argmax(vals@q)]
                    elapsed=(time.perf_counter()-start)*1e3
                    assert winner==oracle[i]
                    hist[pol].append([elapsed,size])
            for name,obs in zip(['16','32','adaptive'],hist):
                a=np.array(obs)
                print(mode,name,len(obs),'exact p50/95/99 ms',np.round(np.percentile(a[:,0],[50,95,99]),4),'unbuffered bytes',int(a[:,1].sum()))
    finally:
        close(h)
        del mm
