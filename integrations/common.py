import os,httpx,time
def forward(asset,reading):
    # Target chosen by administrator, not payload. Use localhost or approved HTTPS.
    base=os.getenv("TWIN_URL","http://127.0.0.1:8000").rstrip("/")
    from urllib.parse import urlparse
    p=urlparse(base)
    if p.scheme!="https" and not(p.scheme=="http" and p.hostname in {"localhost","127.0.0.1"}):raise RuntimeError("HTTPS or loopback required")
    if not __import__("re").fullmatch(r"[A-Za-z0-9_-]{1,50}",asset):raise ValueError("asset ID invalid")
    with httpx.Client(timeout=5,follow_redirects=False,trust_env=False) as c:
        r=c.post(base+"/api/assets/"+asset+"/telemetry",headers={"Authorization":"Bearer "+os.environ["TWIN_INGEST_TOKEN"]},json=reading)
        r.raise_for_status();return r.json()
