"""Optional genuine MLP experiment on identical synthetic group split; not promoted to API."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np,torch
from twin.engine import dataset
torch.manual_seed(2026);torch.set_num_threads(1)
train,test=dataset()
x=np.array([r[0] for r in train],dtype=np.float32);y=np.array([r[1] for r in train],dtype=np.float32)
mean,std=x.mean(0),x.std(0);scale=100.
xt=torch.tensor((np.array([r[0] for r in test],dtype=np.float32)-mean)/std);yt=np.array([r[1] for r in test])
X=torch.tensor((x-mean)/std);Y=torch.tensor(y[:,None]/scale)
model=torch.nn.Sequential(torch.nn.Linear(5,32),torch.nn.ReLU(),torch.nn.Linear(32,16),torch.nn.ReLU(),torch.nn.Linear(16,1))
opt=torch.optim.Adam(model.parameters(),lr=.01)
for _ in range(200):
    opt.zero_grad();loss=torch.nn.functional.mse_loss(model(X),Y);loss.backward();opt.step()
with torch.no_grad():pred=np.maximum(0,model(xt).numpy().ravel()*scale)
report={"mode":"synthetic holdout only","mae_hours":float(np.mean(abs(pred-yt))),"rmse_hours":float(np.sqrt(np.mean((pred-yt)**2))),"seed":2026,"epochs":200}
(ROOT/"evidence"/"torch_experiment.json").write_text(json.dumps(report,indent=2))
# JSON weights avoids pickle loading; no serving promotion.
(ROOT/"models"/"torch_experiment.json").write_text(json.dumps({"mean":mean.tolist(),"std":std.tolist(),"scale":scale,"weights":{k:v.detach().numpy().tolist() for k,v in model.state_dict().items()}},indent=2))
if __import__("os").getenv("MLFLOW_TRACKING_URI"):
    import mlflow
    with mlflow.start_run():
        mlflow.log_params({"seed":2026,"epochs":200,"dataset":"synthetic"})
        mlflow.log_metrics({k:v for k,v in report.items() if k.endswith("_hours")})
        mlflow.log_artifact(str(ROOT/"models"/"torch_experiment.json"))
print(report)
