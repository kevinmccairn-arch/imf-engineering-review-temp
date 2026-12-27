"""Windows replay. Pass an LF checkout of 3e4c6cd and path to Zig 0.13."""
from pathlib import Path
import sys, inspect, subprocess, tempfile, ctypes, _ctypes, hashlib
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
import research_round143_part2 as p
assert hashlib.sha256(Path(p.__file__).read_bytes().replace(b"\r\n",b"\n")).hexdigest()=="2481d49e52f1620ee73e29669897b577c505d9b6ee2816c9400ebe8d60100f5b"
with tempfile.TemporaryDirectory() as tmp:
    c=Path(tmp)/"masked.c"
    c.write_text(p._C_SOURCE.replace("void fused","__declspec(dllexport) void fused"))
    dll=c.with_suffix(".dll")
    subprocess.check_call([sys.argv[2],"cc","-shared","-O3",str(c),"-o",str(dll)])
    lib=ctypes.CDLL(str(dll))
    src=inspect.getsource(p.run_4_eligibility_aware_packed_topk)
    src=src[:src.index("        c_path =")]+"        lib = winlib\n"+src[src.index("        fn = lib"):]
    for n,m in [(10000,None),(17,1),(32,0),(32,4),(32,5)]:
        test=src
        if m is not None:
            test=test.replace("10000, 384, 100",f"{n}, 384, 1").replace("    pk, sc =",f"    eligible[:] = 0\n    eligible[:{m}] = 1\n    pk, sc =")
        env=dict(vars(p),winlib=lib)
        exec(test,env)
        print("rows",n,"eligible",m if m is not None else "original mask")
        try: print(env["run_4_eligibility_aware_packed_topk"]())
        except (IndexError,ValueError) as e: print(type(e).__name__,str(e))
    _ctypes.FreeLibrary(lib._handle)
