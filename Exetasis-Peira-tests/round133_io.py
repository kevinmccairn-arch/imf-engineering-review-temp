"""Run with NumPy and a Git checkout of Exetasis-Peira as first argument."""
import os,sys,tempfile,subprocess,json
from pathlib import Path
import numpy as np
rev="4e6076cff883fcd8b4bd1190ad9dfd65d32dd06e"
with tempfile.TemporaryDirectory() as td:
    for f in ['research_round126.py','research_round133_part3.py','research_round124.py','research_round133.py','manifold_v1.py','manifold_v2.py']:
        (Path(td)/f).write_bytes(subprocess.check_output(['git','-C',sys.argv[1],'show',rev+':'+f]))
    src=(Path(td)/'research_round133_part3.py').read_text(encoding='utf8')
    (Path(td)/'research_round133_part3.py').write_text(src.replace('import resource\n',''),encoding='utf8')
    sys.path.insert(0,td)



    import research_round133_part3 as p, inspect
    import ctypes as c, time
    from ctypes import wintypes as w
    # Reuse the exact upstream corpus, queries, INT4 shortlist and FP32 oracle.
    src=inspect.getsource(p.run_6_real_storage_study).split('    results:')[0]
    exec(src+'    return D,Q,cand_id,cand_sc,fp32_top1,cand_total_ms\n',vars(p))
    D,Q,idx,scores,oracle,ms=p.run_6_real_storage_study()
    print("INT4 candidate batch 250 ms",ms)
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
    raw=np.empty(66*page,np.uint8)
    buf=raw[(-raw.ctypes.data)%page:][:64*page]
    mm=np.memmap(file,mode='r',dtype=np.float32,shape=D.shape)
    h=open_file(str(file),0x80000000,1,None,3,0x20000000,None) # FILE_FLAG_NO_BUFFERING
    check(h!=c.c_void_p(-1).value)
    try:
        out=np.empty((32,384),np.float32)
        got=w.DWORD()
        modes=['mapped16','original16','sorted16','merged16','merged32']
        hist={m:[] for m in modes}
        for i,q in enumerate(Q):
            for mode in np.roll(modes,i%len(modes)):
                start=time.perf_counter()
                n=int(mode[-2:])
                rows=idx[i,:n]
                size=0
                ranges=[]
                if mode=='mapped16':
                    vals=mm[rows]
                else:
                    order=range(n) if mode=='original16' else np.argsort(rows)
                    for j in order:
                        pos=int(rows[j])*stride
                        begin=pos//page*page
                        end=(pos+stride+page-1)//page*page
                        if mode.startswith('merged') and ranges and begin<=ranges[-1][1]:
                            ranges[-1][1]=max(end,ranges[-1][1])
                            ranges[-1][2].append((j,pos))
                        else: ranges.append([begin,end,[(j,pos)]])
                    for begin,end,parts in ranges:
                        assert end-begin<=buf.size
                        check(seek(h,begin,None,0))
                        check(read(h,buf.ctypes.data,end-begin,c.byref(got),None))
                        assert got.value==end-begin
                        size+=got.value
                        for j,pos in parts: out[j]=buf[pos-begin:pos-begin+stride].view(np.float32)
                    vals=out[:n]
                winner=rows[np.argmax(vals@q)]
                elapsed=(time.perf_counter()-start)*1e3
                assert winner==oracle[i]
                hist[mode].append([elapsed,size,len(ranges)])
        for mode,obs in hist.items():
            a=np.array(obs)
            print(mode,len(obs),'exact p50/95/99 ms',np.round(np.percentile(a[:,0],[50,95,99]),4),'unbuffered bytes',int(a[:,1].sum()),'calls',int(a[:,2].sum()))
    finally:
        close(h)
        del mm
