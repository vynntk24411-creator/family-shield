"""Offline regression + 1 synthetic AI call + backend local regression. No HOLDOUT rerun."""
from pathlib import Path
import subprocess,sys,tempfile,socket,time
import httpx
ROOT=Path(__file__).resolve().parent

def run(args,cwd=ROOT):
    subprocess.run([sys.executable,*map(str,args)],cwd=cwd,check=True)

run([ROOT/'test_ai_release_patch.py'])
with tempfile.TemporaryDirectory() as temp:
    run([ROOT/'check_ai_final.py','--limit','0'],Path(temp))
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
base=f'http://127.0.0.1:{port}/api'
with tempfile.TemporaryFile() as log:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(port)],cwd=ROOT,stdout=log,stderr=log)
    try:
        for _ in range(60):
            if proc.poll() is not None: raise RuntimeError('Local Uvicorn stopped; inspect local startup manually.')
            try:
                if httpx.get(base+'/health',timeout=1,trust_env=False).status_code==200: break
            except httpx.HTTPError: pass
            time.sleep(.5)
        else: raise RuntimeError('Local Uvicorn health check timeout')
        run([ROOT/'test_family_shield_fixed.py','--base-url',base])
    finally:
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait()
print('RELEASE REGRESSION PASSED (local). Original HOLDOUT report unchanged.')
