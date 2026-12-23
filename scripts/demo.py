import os,secrets,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
if "TWIN_TOKENS" not in os.environ:
    keys={}
    for role in ("operator","viewer","reviewer","ingest"):
        token=secrets.token_urlsafe(32);keys[token]={"tenant":"demo","actor":role,"role":role};print(role+": "+token,flush=True)
    os.environ["TWIN_TOKENS"]=json.dumps(keys)
os.environ.setdefault("TWIN_DB","state/demo-"+secrets.token_hex(5)+".db")
os.environ.setdefault("TWIN_SEED","1")
import uvicorn
uvicorn.run("twin.app:app",host="127.0.0.1",port=8000)
