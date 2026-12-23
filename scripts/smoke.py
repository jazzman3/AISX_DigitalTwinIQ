"""Real localhost Uvicorn smoke using temporary database and ephemeral token."""
import os,sys,subprocess,tempfile,time,json,socket
from pathlib import Path
import httpx
root=Path(__file__).resolve().parents[1]
with socket.socket() as s:s.bind(("127.0.0.1",0));port=s.getsockname()[1]
with tempfile.TemporaryDirectory() as d:
    key="x"*40
    env={**os.environ,"TWIN_TOKENS":json.dumps({key:{"tenant":"smoke","actor":"owner","role":"operator"}}),"TWIN_DB":d+"/db","TWIN_SEED":"1"}
    p=subprocess.Popen([sys.executable,"-m","uvicorn","twin.app:app","--port",str(port)],cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        url=f"http://127.0.0.1:{port}"
        with httpx.Client(base_url=url,headers={"Authorization":"Bearer "+key},timeout=3,trust_env=False) as client:
            for _ in range(60):
                try:
                    if client.get("/health").status_code==200:break
                except httpx.HTTPError:time.sleep(.1)
            else:raise RuntimeError("server not ready")
            assert "DigitalTwinIQ" in client.get("/").text
            a=client.get("/api/assets").json();assert len(a)==4
            assert client.post("/api/assets/P-204/analyze",json={}).json()["review"]
            assert len(client.post("/api/assets/P-204/scenarios",json={"hours":24}).json()["cases"])==3
            print("PASS: Uvicorn localhost, HTML, four assets, analysis, three scenario cases.")
    finally:p.terminate();p.wait(timeout=10)
