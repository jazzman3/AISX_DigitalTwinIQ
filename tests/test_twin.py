import os,json,tempfile,time,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from twin.app import app
from twin.engine import simulate,train_linear,queue_sim,scenarios,dataset
KEYS={"operator":"o"*40,"reviewer":"r"*40,"viewer":"v"*40,"ingest":"i"*40,"other":"x"*40,"self":"s"*40}
TOK={KEYS[k]:{"tenant":"A","actor":k,"role":k} for k in ("operator","reviewer","viewer","ingest")}
TOK[KEYS["other"]]={"tenant":"B","actor":"reviewer","role":"reviewer"}
TOK[KEYS["self"]]={"tenant":"A","actor":"operator","role":"reviewer"}
class Engine(unittest.TestCase):
 def test_reproducible(self):self.assertEqual(simulate("pump"),simulate("pump"))
 def test_physics_monotonic(self):
    a=simulate("pump",80,.65,noise=False);b=simulate("pump",80,1.,noise=False)
    self.assertLess(a[-1]["wear"],b[-1]["wear"]);self.assertLess(a[-1]["temperature"],b[-1]["temperature"])
 def test_failure(self):self.assertTrue(simulate("pump",100,1.,wear0=.5,rate=.02)[-1]["failed"])
 def test_split(self):
    a,b=dataset();self.assertFalse({x[2] for x in a}&{x[2] for x in b})
 def test_model_beats_baseline(self):
    m=train_linear()["evaluation"];self.assertLess(m["model"]["mae_hours"],m["baseline"]["mae_hours"]);self.assertEqual(m["test_trajectories"],24)
 def test_queue(self):
    self.assertGreater(queue_sim(workers=1)["mean_wait_hours"],queue_sim(workers=2)["mean_wait_hours"])
 def test_scenario(self):
    a=scenarios("pump",40,17,.3,.007);self.assertEqual(len(a["cases"]),3);self.assertIn(a["best_synthetic_objective_load"],[.65,.8,1.])
class API(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{"TWIN_TOKENS":json.dumps(TOK),"TWIN_DB":self.tmp.name+"/db","TWIN_SEED":"1"});self.env.start()
    self.c=TestClient(app);self.c.__enter__()
 def tearDown(self):self.c.__exit__(None,None,None);self.env.stop();self.tmp.cleanup()
 def h(self,k="operator"):return {"Authorization":"Bearer "+KEYS[k]}
 def asset(self,mode="external",id="E-1"):
    return self.c.post("/api/assets",headers=self.h(),json={"id":id,"kind":"pump","label":"Demo","mode":mode})
 def reading(self,stamp=None):return {"stamp":stamp or int(time.time()),"temperature":65,"vibration":2.1,"pressure":75,"power":12.3,"load":.8}
 def ingest(self,r=None,k="ingest",i="E-1"):return self.c.post("/api/assets/"+i+"/telemetry",headers=self.h(k),json=r or self.reading())
 def test_auth(self):
    self.assertEqual(self.c.get("/api/assets").status_code,401);self.assertEqual(self.c.get("/api/assets",headers=self.h("ingest")).status_code,403)
 def test_seed(self):
    a=self.c.get("/api/assets",headers=self.h()).json();self.assertEqual(len(a),4);self.assertTrue(all(x["latest"] for x in a))
 def test_tenant(self):
    self.assertEqual(self.c.get("/api/assets",headers=self.h("other")).json(),[])
    self.assertEqual(self.c.get("/api/assets/P-204/telemetry",headers=self.h("other")).status_code,404)
 def test_role(self):
    self.assertEqual(self.c.post("/api/assets/P-204/analyze",headers=self.h("viewer"),json={}).status_code,403)
 def test_external_rul_unavailable(self):
    self.asset();self.assertEqual(self.ingest().json()["status"],"accepted")
    a=self.c.post("/api/assets/E-1/analyze",headers=self.h(),json={}).json()
    self.assertIsNone(a["rul_hours"]);self.assertEqual(a["source"],"external")
 def test_duplicate_conflict(self):
    self.asset();r=self.reading();self.assertEqual(self.ingest(r).json()["status"],"accepted");self.assertEqual(self.ingest(r).json()["status"],"duplicate")
    self.assertEqual(self.ingest({**r,"pressure":80}).status_code,409)
 def test_outoforder(self):
    self.asset();r=self.reading();self.ingest(r);self.assertEqual(self.ingest({**r,"stamp":r["stamp"]-1}).status_code,409)
 def test_validation(self):
    self.asset();self.assertEqual(self.ingest({**self.reading(),"vibration":-1}).status_code,422)
    self.assertEqual(self.ingest(self.reading(int(time.time())+999)).status_code,422)
 def test_ingest_cannot_seed(self):self.assertEqual(self.ingest(i="P-204").status_code,403)
 def test_review(self):
    a=self.c.post("/api/assets/P-204/analyze",headers=self.h(),json={}).json();i=a["review"]
    self.assertEqual(self.c.post("/api/reviews/"+i,headers=self.h("other"),json={"accept":True}).status_code,404)
    self.assertEqual(self.c.post("/api/reviews/"+i,headers=self.h("self"),json={"accept":True}).status_code,403)
    r=self.c.post("/api/reviews/"+i,headers=self.h("reviewer"),json={"accept":True});self.assertFalse(r.json()["physical_action"])
    self.assertEqual(self.c.post("/api/reviews/"+i,headers=self.h("reviewer"),json={"accept":False}).status_code,409)
 def test_scenario_no_telemetry_mutation(self):
    p="/api/assets/P-204/telemetry";before=self.c.get(p,headers=self.h()).json()
    a=self.c.post("/api/assets/P-204/scenarios",headers=self.h(),json={"hours":24}).json()
    self.assertEqual(len(a["cases"]),3);self.assertEqual(before,self.c.get(p,headers=self.h()).json())
    self.assertEqual(self.c.get("/api/runs/"+a["run"],headers=self.h("other")).status_code,404)
 def test_audit(self):
    self.asset();self.assertTrue(any(x["kind"]=="asset_created" for x in self.c.get("/api/audit",headers=self.h()).json()))
 def test_benchmark(self):self.assertEqual(self.c.get("/api/benchmark",headers=self.h("viewer")).json()["test_trajectories"],24)
 def test_queue_api(self):self.assertEqual(self.c.post("/api/queue",headers=self.h(),json={}).json()["jobs"],20)
if __name__=="__main__":unittest.main()
