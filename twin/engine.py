"""Reduced-order synthetic digital twin. No real asset calibration or control."""
import math,json
from pathlib import Path
import numpy as np
PROFILES={
 "pump":{"temp":55,"vib":1.4,"pressure":80,"power":12},
 "compressor":{"temp":72,"vib":2.1,"pressure":110,"power":25},
 "turbine":{"temp":78,"vib":1.8,"pressure":95,"power":40},
 "robot":{"temp":45,"vib":1.0,"pressure":65,"power":5},
 "conveyor":{"temp":48,"vib":1.1,"pressure":70,"power":8},
 "transformer":{"temp":62,"vib":0.8,"pressure":60,"power":20},
}
# Pressure is generic demo units for all asset classes, not physical calibrated sensor.
FIELDS=("temperature","vibration","pressure","power","load")
def simulate(kind,steps=72,load=0.8,seed=17,wear0=0.05,rate=0.007,noise=True):
    p=PROFILES[kind];rng=np.random.default_rng(seed);wear=wear0;temp=p["temp"];out=[]
    for h in range(steps):
        # Lumped first-order thermal relaxation; wear evolves per simulated hour.
        equilibrium=p["temp"]+12*(load-0.8)+24*wear
        temp=equilibrium+(temp-equilibrium)*math.exp(-1/3)
        n=rng.normal(0,1,4) if noise else np.zeros(4)
        row={"hour":h,"temperature":round(temp+n[0]*.55,5),
             "vibration":round(p["vib"]*(1+1.9*wear+0.3*(load-.8))+n[1]*.035,5),
             "pressure":round(p["pressure"]*(1-.25*wear+.1*(load-.8))+n[2]*.6,5),
             "power":round(p["power"]*(load/.8)*(1+.23*wear)+n[3]*.05,5),
             "load":load,"wear":round(wear,6),"failed":wear>=1}
        out.append(row)
        wear+=rate*(load/.8)**2
    return out
def features(kind,row):
    p=PROFILES[kind]
    return [(row["temperature"]-p["temp"])/24,row["vibration"]/p["vib"]-1,1-row["pressure"]/p["pressure"],row["power"]/p["power"],row["load"]]
def dataset(seed=2026,groups=120):
    rng=np.random.default_rng(seed);train=[];test=[]
    for i in range(groups):
        kind=list(PROFILES)[i%len(PROFILES)];load=float(rng.uniform(.65,1.05));rate=float(rng.uniform(.006,.010));w=float(rng.uniform(.02,.18))
        length=math.ceil((1-w)/(rate*(load/.8)**2))+1
        rows=simulate(kind,length,load,seed+i,w,rate)
        for row in rows[::3]:
            # Labels derived only from the known simulation failure boundary.
            rul=max(0,(1-row["wear"])/(rate*(load/.8)**2))
            (test if i%5==0 else train).append((features(kind,row),rul,i))
    return train,test
def train_linear(seed=2026):
    train,test=dataset(seed);x=np.array([r[0] for r in train]);y=np.array([r[1] for r in train])
    mean=x.mean(axis=0);std=x.std(axis=0);xx=np.column_stack([np.ones(len(x)),(x-mean)/std])
    reg=np.eye(xx.shape[1])*.2;reg[0,0]=0
    coef=np.linalg.solve(xx.T@xx+reg,xx.T@y)
    xt=np.array([r[0] for r in test]);yt=np.array([r[1] for r in test])
    pred=np.maximum(0,np.column_stack([np.ones(len(xt)),(xt-mean)/std])@coef)
    base=np.full(len(yt),np.median(y));err=np.abs(pred-yt)
    def metrics(p):
        actual=yt<=24;forecast=p<=24
        tp=int((actual&forecast).sum());fp=int((~actual&forecast).sum());fn=int((actual&~forecast).sum())
        return {"mae_hours":round(float(np.mean(abs(p-yt))),3),"rmse_hours":round(float(np.sqrt(np.mean((p-yt)**2))),3),"precision_24h":round(tp/max(1,tp+fp),3),"recall_24h":round(tp/max(1,tp+fn),3),"tp":tp,"fp":fp,"fn":fn}
    model={"version":"synthetic-ridge-v1","seed":seed,"mean":mean.tolist(),"std":std.tolist(),"coef":coef.tolist(),"median":float(np.median(y)),"residual_p90_hours":round(float(np.quantile(err,.9)),3),
           "evaluation":{"train_rows":len(train),"test_rows":len(test),"train_trajectories":len(set(r[2] for r in train)),"test_trajectories":len(set(r[2] for r in test)),"model":metrics(pred),"baseline":metrics(base),"split":"entire trajectory, every fifth trajectory held out","data":"synthetic only"}}
    return model
def predict(model,kind,row):
    x=np.array(features(kind,row));z=(x-np.array(model["mean"]))/np.array(model["std"])
    if (abs(z)>5).any():return None
    return round(max(0,float(np.array([1,*z])@np.array(model["coef"]))),2)
def analyze(kind,row,model,source):
    p=PROFILES[kind];load=row["load"]
    expected={"temperature":p["temp"]+12*(load-.8),"vibration":p["vib"]*(1+.3*(load-.8)),"pressure":p["pressure"]*(1+.1*(load-.8)),"power":p["power"]*load/.8}
    residuals={"thermal":(row["temperature"]-expected["temperature"])/12,"vibration":(row["vibration"]/expected["vibration"]-1)/.8,"pressure":(1-row["pressure"]/expected["pressure"])/.12,"power":(row["power"]/expected["power"]-1)/.12}
    score=max(0,*residuals.values())
    status="elevated" if score>=1 else ("watch" if score>=.6 else "nominal")
    rul=predict(model,kind,row) if source=="synthetic" else None
    drivers=[k for k,v in residuals.items() if v>=.6]
    hypotheses={"thermal":"thermal load or cooling hypothesis","vibration":"mechanical wear or imbalance hypothesis","pressure":"flow or sensor deviation hypothesis","power":"load or efficiency deviation hypothesis"}
    return {"condition":status,"stress_index":round(score,3),"drivers":drivers,
            "rul_hours":rul,"rul_uncertainty_p90_hours":model["residual_p90_hours"] if rul is not None else None,
            "model_version":model["version"],"source":source,"agents":[
                {"name":"monitor","finding":status+" synthetic-reference deviation; inspect freshness and units"},
                {"name":"diagnostics","finding":"; ".join(hypotheses[k] for k in drivers) or "No elevated reference residual"},
                {"name":"prediction","finding":f"Synthetic estimated time to threshold: {rul} h" if rul is not None else "RUL unavailable; domain or range not validated"},
                {"name":"maintenance","finding":"Engineering review suggested; no physical action authorized" if drivers else "Continue observation; no safety inference"}]}
def scenarios(kind,steps,seed,wear,rate):
    result=[]
    for load in (.65,.8,1.0):
        rows=simulate(kind,steps,load,seed,wear,rate,False)
        energy=sum(r["power"] for r in rows)
        failures=sum(r["failed"] for r in rows)
        result.append({"load":load,"energy_kwh_proxy":round(energy,2),"output_proxy":round(steps*load,2),"failed_steps":failures,"end_wear":rows[-1]["wear"],"series":rows})
    # Explicit artificial objective; no operating recommendation.
    for r in result:r["objective"]=round(r["output_proxy"]-.02*r["energy_kwh_proxy"]-5*r["failed_steps"],3)
    return {"cases":result,"best_synthetic_objective_load":max(result,key=lambda r:r["objective"])["load"],"objective":"output proxy - 0.02*energy proxy - 5*failed steps; arbitrary demo weights"}
def queue_sim(jobs=20,arrival=1.0,service=1.3,workers=2):
    import heapq
    available=[0.0]*workers;heapq.heapify(available);waits=[];finish=[]
    for i in range(jobs):
        at=i*arrival;slot=heapq.heappop(available);start=max(at,slot);done=start+service
        waits.append(start-at);finish.append(done);heapq.heappush(available,done)
    return {"jobs":jobs,"workers":workers,"mean_wait_hours":round(sum(waits)/jobs,4),"max_wait_hours":round(max(waits),4),"makespan_hours":round(max(finish),4),"engine":"discrete event heap"}
