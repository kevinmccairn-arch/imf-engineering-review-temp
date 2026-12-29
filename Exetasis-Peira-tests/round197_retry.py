"""Windows experiment only. Uses the Part 2 fixture with bounded I/O retries."""
import sys, tempfile, json
from pathlib import Path
import round197_check as check
check.rev='644416ecc1dd44ad38964896f70696ff78f92ae6'
with tempfile.TemporaryDirectory() as td:
    for name in ('research_round197_part2','round197_worker','round196_worker','round195_worker','round194_worker','round193_worker','round192_worker','round191_worker','round190_worker','round189_worker','round185_worker','round184_worker','round183_worker','round182_worker','round181_worker','research_round181_part6','round186_worker','research_round158','round154_worker','round134_worker','round135_worker','round136_worker','research_round126','round158_worker','research_round124','manifold_v1','manifold_v2'):
        (Path(td)/(name+'.py')).write_bytes(check.get(name+'.py'))
    sys.path.insert(0,td)
    import round197_worker as w
    import research_round197_part2 as r
    import threading,contextlib,io,time,os,traceback
    r.OUT_DIR=Path(td)/'sidecar'
    r._git_head=lambda:check.rev
    class TestOS:
        def __getattr__(self,name):
            return getattr(os,name)
        def replace(self,src,dst):
            for attempt in range(limit+1):
                try:
                    return os.replace(src,dst)
                except PermissionError as exc:
                    errors.append(exc.winerror)
                    if attempt>=limit or exc.winerror not in (5,32,33): raise
                    time.sleep(min(.001*2**attempt,.032))
    r.os=TestOS()
    original=r.AuthBoundCompactCacheV197.query_dual_channel_authoritative
    def read_again(self,*args,**kwargs):
        for attempt in range(11):
            try:
                return original(self,*args,**kwargs)
            except PermissionError as exc:
                sidecar=str(exc.filename).endswith('.meta.json')
                read_errors.append((exc.winerror,exc.errno,sidecar))
                if attempt==10 or not sidecar or (exc.winerror not in (5,32,33) and exc.errno!=13): raise
                time.sleep(min(.001*2**attempt,.032))
    r.AuthBoundCompactCacheV197.query_dual_channel_authoritative=read_again
    for limit in [10,10]:
        read_errors=[]
        errors,failures=[],[]
        threading.excepthook=lambda ex:failures.append((ex.exc_type.__name__,[f.name for f in traceback.extract_tb(ex.exc_traceback)]))
        with contextlib.redirect_stdout(io.StringIO()):
            rc=r.main()
        result=json.loads((r.OUT_DIR/'results.json').read_text())
        print('read errors',len(read_errors),set(read_errors),'retry limit',limit,'replace errors',len(errors),set(errors),'thread failures',failures,'writes',result['writer_atomic_rewrites'],'reads',result['stats'],'truncation',result['truncated_sidecar_fail_closed_ok'],'rc',rc)
