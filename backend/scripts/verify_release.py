"""Offline regression + 1 synthetic AI call + backend local regression. No HOLDOUT rerun."""
from pathlib import Path
import subprocess,sys,tempfile,socket,time
import httpx
ROOT=Path(__file__).resolve().parents[1]
import argparse
p=argparse.ArgumentParser();p.add_argument("--live",action="store_true",help="Run demo API tests using configured Supabase and VietAPI");p.add_argument("--online",action="store_true",help="Test deployed demo API instead of starting local server");p.add_argument("--recovery",action="store_true",help="Also test Recovery fixture (one additional AI request)");a=p.parse_args()
if (a.online or a.recovery) and not a.live: p.error("--online and --recovery require --live")

def run(args,cwd=ROOT):
    subprocess.run([sys.executable,*map(str,args)],cwd=cwd,check=True)

run(['-m','unittest','discover','-s','tests/unit','-v'])
if not a.live: sys.exit(0)
if a.online:
    origin='https://family-shield-backend-xwgs.onrender.com'
    run([ROOT/'tests/integration/ai_api.py','--base-url',origin])
    if a.recovery: run([ROOT/'tests/integration/ai_api.py','--base-url',origin,'--fixture','DEMO_RECOVERY'])
    run([ROOT/'tests/integration/backend_api.py','--base-url',origin+'/api'])
    print('ONLINE RELEASE REGRESSION PASSED')
    sys.exit(0)
run([ROOT/'tests/integration/ai_api.py'])
if a.recovery: run([ROOT/'tests/integration/ai_api.py','--fixture','DEMO_RECOVERY'])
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
        run([ROOT/'tests/integration/backend_api.py','--base-url',base])
    finally:
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait()
print('RELEASE REGRESSION PASSED (local). Original HOLDOUT report unchanged.')
