import os,json,sqlite3,hmac,uuid,time,re
from pathlib import Path
from contextlib import contextmanager,asynccontextmanager
from typing import Literal
from fastapi import FastAPI,HTTPException,Header,Depends,Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse,JSONResponse
from pydantic import BaseModel,Field,ConfigDict
from .engine import PROFILES,FIELDS,simulate,analyze,scenarios,queue_sim
ROOT=Path(__file__).resolve().parent.parent
def now():return int(time.time())
def uid():return uuid.uuid4().hex
class Store:
    def __init__(self,path):
        self.path=path;Path(path).parent.mkdir(parents=True,exist_ok=True)
        with self.tx() as c:c.executescript("""
        CREATE TABLE IF NOT EXISTS assets(tenant TEXT NOT NULL,id TEXT NOT NULL,kind TEXT NOT NULL,label TEXT NOT NULL,mode TEXT NOT NULL,PRIMARY KEY(tenant,id));
        CREATE TABLE IF NOT EXISTS readings(tenant TEXT NOT NULL,asset TEXT NOT NULL,stamp INTEGER NOT NULL,body TEXT NOT NULL,PRIMARY KEY(tenant,asset,stamp),FOREIGN KEY(tenant,asset) REFERENCES assets(tenant,id));
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,tenant TEXT NOT NULL,asset TEXT NOT NULL,actor TEXT NOT NULL,stamp INTEGER NOT NULL,kind TEXT NOT NULL,body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY,tenant TEXT NOT NULL,run TEXT NOT NULL,actor TEXT NOT NULL,state TEXT NOT NULL,reviewer TEXT NOT NULL,created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,tenant TEXT NOT NULL,actor TEXT NOT NULL,stamp INTEGER NOT NULL,kind TEXT NOT NULL,ref TEXT NOT NULL);
        """)
    @contextmanager
    def tx(self):
        c=sqlite3.connect(self.path,timeout=10);c.row_factory=sqlite3.Row;c.execute("PRAGMA foreign_keys=ON")
        try:c.execute("BEGIN IMMEDIATE");yield c;c.commit()
        except BaseException:c.rollback();raise
        finally:c.close()
    def event(self,c,p,kind,ref):c.execute("INSERT INTO audit VALUES(?,?,?,?,?,?)",(uid(),p["tenant"],p["actor"],now(),kind,ref))
    def asset(self,c,p,i):
        r=c.execute("SELECT * FROM assets WHERE tenant=? AND id=?",(p["tenant"],i)).fetchone()
        if not r:raise HTTPException(404,"asset not found")
        return dict(r)
    def seed(self,p):
        with self.tx() as c:
            if c.execute("SELECT 1 FROM assets WHERE tenant=?",(p["tenant"],)).fetchone():return
            for i,kind,label,w in [("P-204","pump","Process pump",.35),("C-301","compressor","Gas compressor",.1),("GT-101","turbine","Gas turbine",.48),("R-402","robot","Robot joint surrogate",.06)]:
                c.execute("INSERT INTO assets VALUES(?,?,?,?,?)",(p["tenant"],i,kind,label,"synthetic"))
                rows=simulate(kind,48,.8,17,w,.007)
                start=now()-47*3600
                for j,r in enumerate(rows):c.execute("INSERT INTO readings VALUES(?,?,?,?)",(p["tenant"],i,start+j*3600,json.dumps({k:r[k] for k in FIELDS})))
            self.event(c,p,"seed","synthetic-fleet")
@asynccontextmanager
async def lifespan(app):
    raw=json.loads(os.environ["TWIN_TOKENS"])
    if not raw or not isinstance(raw,dict):raise RuntimeError("tokens required")
    for key,p in raw.items():
        if key.startswith("REPLACE_") or len(key)<32 or not isinstance(p,dict) or set(p)!={"tenant","actor","role"} or p["role"] not in {"operator","viewer","reviewer","ingest"} or not all(isinstance(p[x],str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}",p[x]) for x in ("tenant","actor")):raise RuntimeError("invalid token configuration")
    app.state.keys=raw;app.state.db=Store(os.getenv("TWIN_DB","state/twin.db"))
    app.state.model=json.loads((ROOT/"models/synthetic_ridge.json").read_text())
    if os.getenv("TWIN_SEED","0")=="1":
        for p in raw.values():
            if p["role"]=="operator":app.state.db.seed(p)
    yield
app=FastAPI(title="AISX DigitalTwinIQ",version="1.0.0",lifespan=lifespan)
@app.middleware("http")
async def headers(req:Request,call_next):
    if req.method in {"POST","PUT"} and len(await req.body())>65536:return JSONResponse({"detail":"payload too large"},413)
    r=await call_next(req);r.headers["Cache-Control"]="no-store";r.headers["X-Content-Type-Options"]="nosniff";r.headers["X-Frame-Options"]="DENY";r.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'";return r
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
@app.get("/")
def home():return FileResponse(ROOT/"static/index.html")
@app.get("/health")
def health():return {"status":"ok","mode":"advisory-only","model":app.state.model["version"]}
def who(authorization:str=Header("")):
    if authorization.startswith("Bearer ") and len(authorization)<520:
        for key,p in app.state.keys.items():
            if hmac.compare_digest(key.encode(),authorization[7:].encode()):return p
    raise HTTPException(401,"unauthorized")
def allow(p,*roles):
    if p["role"] not in roles:raise HTTPException(403,"forbidden")
def readrole(p):allow(p,"operator","viewer","reviewer")
class Asset(BaseModel):
    model_config=ConfigDict(extra="forbid")
    id:str=Field(pattern=r"^[A-Za-z0-9_-]{1,50}$")
    kind:Literal["pump","compressor","turbine","robot","conveyor","transformer"]
    label:str=Field(min_length=1,max_length=80)
    mode:Literal["external","synthetic"]
class Reading(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    stamp:int=Field(ge=1)
    temperature:float=Field(ge=-80,le=600)
    vibration:float=Field(ge=0,le=100)
    pressure:float=Field(gt=0,le=10000)
    power:float=Field(ge=0,le=100000)
    load:float=Field(ge=.1,le=1.5)
class Scenario(BaseModel):
    model_config=ConfigDict(extra="forbid")
    hours:int=Field(default=72,ge=2,le=250)
    seed:int=Field(default=17,ge=0,le=1000000)
    wear:float=Field(default=.2,ge=0,le=.99)
    rate:float=Field(default=.007,ge=.001,le=.02)
class Queue(BaseModel):
    model_config=ConfigDict(extra="forbid")
    jobs:int=Field(default=20,ge=1,le=1000)
    arrival:float=Field(default=1,gt=0,le=100)
    service:float=Field(default=1.3,gt=0,le=100)
    workers:int=Field(default=2,ge=1,le=20)
class Review(BaseModel):
    model_config=ConfigDict(extra="forbid")
    accept:bool
@app.get("/api/me")
def me(p=Depends(who)):return p
@app.get("/api/assets")
def assets(p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:
        out=[]
        for a in c.execute("SELECT * FROM assets WHERE tenant=? ORDER BY id",(p["tenant"],)):
            a=dict(a);r=c.execute("SELECT stamp,body FROM readings WHERE tenant=? AND asset=? ORDER BY stamp DESC LIMIT 1",(p["tenant"],a["id"])).fetchone()
            a["latest"]={**json.loads(r["body"]),"stamp":r["stamp"]} if r else None
            a["assessment"]=analyze(a["kind"],a["latest"],app.state.model,a["mode"]) if r else None
            a["freshness"]="stale" if r and now()-r["stamp"]>7200 else ("current" if r else "missing")
            out.append(a)
        return out
@app.post("/api/assets",status_code=201)
def create(a:Asset,p=Depends(who)):
    allow(p,"operator");db=app.state.db
    with db.tx() as c:
        try:c.execute("INSERT INTO assets VALUES(?,?,?,?,?)",(p["tenant"],a.id,a.kind,a.label,a.mode))
        except sqlite3.IntegrityError:raise HTTPException(409,"already exists")
        db.event(c,p,"asset_created",a.id);return {"id":a.id}
@app.get("/api/assets/{i}/telemetry")
def history(i:str,p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:
        db.asset(c,p,i);rows=c.execute("SELECT stamp,body FROM readings WHERE tenant=? AND asset=? ORDER BY stamp DESC LIMIT 500",(p["tenant"],i)).fetchall()
        return [{**json.loads(r["body"]),"stamp":r["stamp"]} for r in reversed(rows)]
@app.post("/api/assets/{i}/telemetry")
def ingest(i:str,r:Reading,p=Depends(who)):
    allow(p,"operator","ingest");db=app.state.db
    if r.stamp>now()+300:raise HTTPException(422,"future timestamp")
    with db.tx() as c:
        a=db.asset(c,p,i)
        if p["role"]=="ingest" and a["mode"]!="external":raise HTTPException(403,"external asset required")
        body=json.dumps(r.model_dump(exclude={"stamp"}),sort_keys=True)
        existing=c.execute("SELECT body FROM readings WHERE tenant=? AND asset=? AND stamp=?",(p["tenant"],i,r.stamp)).fetchone()
        if existing:
            if json.loads(existing["body"])==json.loads(body):return {"status":"duplicate"}
            raise HTTPException(409,"timestamp conflict")
        last=c.execute("SELECT MAX(stamp) AS stamp FROM readings WHERE tenant=? AND asset=?",(p["tenant"],i)).fetchone()["stamp"]
        if last is not None and r.stamp<last:raise HTTPException(409,"out of order")
        c.execute("INSERT INTO readings VALUES(?,?,?,?)",(p["tenant"],i,r.stamp,body));db.event(c,p,"telemetry",i)
        return {"status":"accepted"}
@app.post("/api/assets/{i}/analyze")
def assess(i:str,p=Depends(who)):
    allow(p,"operator");db=app.state.db
    with db.tx() as c:
        a=db.asset(c,p,i);r=c.execute("SELECT stamp,body FROM readings WHERE tenant=? AND asset=? ORDER BY stamp DESC LIMIT 1",(p["tenant"],i)).fetchone()
        if not r:raise HTTPException(409,"no telemetry")
        result=analyze(a["kind"],json.loads(r["body"]),app.state.model,a["mode"]);result["stamp"]=r["stamp"];result["stale"]=now()-r["stamp"]>7200
        run=uid();c.execute("INSERT INTO runs VALUES(?,?,?,?,?,?,?)",(run,p["tenant"],i,p["actor"],now(),"assessment",json.dumps(result)))
        review=uid();c.execute("INSERT INTO reviews VALUES(?,?,?,?,?,?,?)",(review,p["tenant"],run,p["actor"],"pending","",now()))
        db.event(c,p,"assessment",run);return {"run":run,"review":review,**result}
@app.post("/api/assets/{i}/scenarios")
def scenario(i:str,s:Scenario,p=Depends(who)):
    allow(p,"operator");db=app.state.db
    with db.tx() as c:a=db.asset(c,p,i)
    result=scenarios(a["kind"],s.hours,s.seed,s.wear,s.rate)
    with db.tx() as c:
        run=uid();c.execute("INSERT INTO runs VALUES(?,?,?,?,?,?,?)",(run,p["tenant"],i,p["actor"],now(),"scenario",json.dumps({"parameters":s.model_dump(),**result})));db.event(c,p,"scenario",run)
    return {"run":run,"parameters":s.model_dump(),**result}
@app.post("/api/queue")
def queue(q:Queue,p=Depends(who)):
    allow(p,"operator");return queue_sim(**q.model_dump())
@app.get("/api/benchmark")
def benchmark(p=Depends(who)):
    readrole(p);return {"version":app.state.model["version"],**app.state.model["evaluation"],"residual_p90_hours":app.state.model["residual_p90_hours"]}
@app.get("/api/runs")
def runs(p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:return [dict(r) for r in c.execute("SELECT id,asset,actor,stamp,kind FROM runs WHERE tenant=? ORDER BY stamp DESC LIMIT 100",(p["tenant"],))]
@app.get("/api/runs/{i}")
def run_detail(i:str,p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:
        r=c.execute("SELECT * FROM runs WHERE tenant=? AND id=?",(p["tenant"],i)).fetchone()
        if not r:raise HTTPException(404,"run not found")
        return {**dict(r),"body":json.loads(r["body"])}
@app.get("/api/reviews")
def reviews(p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:return [dict(r) for r in c.execute("SELECT * FROM reviews WHERE tenant=? ORDER BY created DESC LIMIT 100",(p["tenant"],))]
@app.post("/api/reviews/{i}")
def review(i:str,r:Review,p=Depends(who)):
    allow(p,"reviewer");db=app.state.db
    with db.tx() as c:
        row=c.execute("SELECT * FROM reviews WHERE tenant=? AND id=?",(p["tenant"],i)).fetchone()
        if not row:raise HTTPException(404,"review not found")
        if p["actor"]==row["actor"]:raise HTTPException(403,"independent review required")
        if row["state"]!="pending":raise HTTPException(409,"already reviewed")
        state="accepted_advisory" if r.accept else "rejected_advisory"
        c.execute("UPDATE reviews SET state=?,reviewer=? WHERE id=?",(state,p["actor"],i));db.event(c,p,state,i)
        return {"state":state,"physical_action":False}
@app.get("/api/audit")
def audit(p=Depends(who)):
    readrole(p);db=app.state.db
    with db.tx() as c:return [dict(r) for r in c.execute("SELECT * FROM audit WHERE tenant=? ORDER BY stamp DESC LIMIT 200",(p["tenant"],))]
