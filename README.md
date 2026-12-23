# AISX DigitalTwinIQ v1.0.0
Industrial digital twin and predictive intelligence engineering reference. Architecture: physical/virtual sources -> read-only telemetry adapters and REST -> tenant-scoped data -> reduced-order simulation and prediction -> deterministic decision-support stages -> dashboard and human review. No physical equipment control. All profiles are synthetic, not calibrated engineering models. External readings can be stored and displayed, but the model withholds RUL for external assets.

## Quick start
Python 3.12 recommended, no GPU for core.
Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/demo.py
```
Linux/macOS: use .venv/bin/python. Open http://127.0.0.1:8000. Copy random operator token; seeded fleet has 4 assets with 48 hourly readings each. Select asset, inspect chart, analyze, open scenario lab, compare load cases and queue. Use reviewer token in second tab to accept/reject advisory. No real equipment action follows acceptance. Viewer is read-only, ingest role can append external asset samples only. Demo DB and tokens new on each run unless configured.

## Model and benchmarks
`python scripts/train.py` regenerates synthetic ridge model and benchmark JSON (120 trajectories across six profiles; 96 train, 24 held out as entire trajectories). Labels calculated from the simulation wear=1 threshold; no real failure labels. Five normalized features derived from sensor data and load. Training median baseline. 3,564 train rows, 806 test rows. Observed holdout MAE 7.898 vs 28.719 simulated hours, RMSE 9.775 vs 34.413, 24-hour precision .916, recall .828; median baseline predicts no 24h failures. Residual p90 is descriptive held-out error, not a calibrated confidence interval. Prediction withheld for external data and for standardized feature magnitude >5. Input conditions remain illustrative even if synthetic; no physical safe-life conclusions. Optional `pip install -r requirements-ml.txt`; `python scripts/train_torch.py` trains an experimental MLP on same group split, saves JSON weights and metrics; MLflow logging when MLFLOW_TRACKING_URI configured. Not automatically promoted; torch/MLflow unavailable here.

## Interfaces
- GET /health, /openapi.json; GET /api/me. Strict CSP may block Swagger UI; use schema or HTTP clients.
- GET /api/assets and /api/assets/{id}/telemetry (latest 500 ascending); POST /api/assets operator {id,kind,label,mode:synthetic|external}; kinds pump/compressor/turbine/robot/conveyor/transformer.
- POST /api/assets/{id}/telemetry operator/ingest {stamp: epoch seconds,temperature: C,vibration: mm/s,pressure: generic demo units,power:kW,load:fraction}. Reject future >300s, invalid ranges, conflicting duplicate and out-of-order; identical duplicate idempotent. Ingest role external only. Tenant comes from credential, asset ID configured at connector.
- POST /api/assets/{id}/analyze operator: latest sample, residuals, synthetic RUL, deterministic monitoring/diagnostics/prediction/maintenance stages, pending advisory review.
- POST /api/assets/{id}/scenarios operator: {hours, seed, wear, rate}, compare loads .65/.8/1.0; no measured telemetry mutation, starts hypothetical wear and rate; objective arbitrary demo coefficients. GET /api/runs, /api/runs/{id}.
- POST /api/queue operator {jobs,arrival,service,workers}; deterministic heap event simulation. Optional SimPy cross-check integrations/simpy_queue.py.
- GET /api/benchmark, /api/reviews, /api/audit; POST /api/reviews/{id} reviewer {accept:boolean}. Separate actor, same tenant, final decision, no commands.
- All non-health APIs require bearer token; read roles operator/viewer/reviewer. SQLite, single process/replica. Polling every 5s optional, no guaranteed streaming or hard real-time performance.

## Deployment
Replace .env.example tokens with random secrets.token_urlsafe(32) values and set TWIN_SEED 0 for empty external pilot. Stable TWIN_DB path for persistence. docker compose up --build -d binds loopback; reverse proxy TLS, OIDC service identity, body/rate limits, secret manager, encrypted volumes, monitoring and backups required before real deployment. K8s manifest requires Secret digitaltwiniq-config, PVC digitaltwiniq-data, private registry image; single replica/Recreate for SQLite. No public service. Docker/K8s untested here.

## Read-only optional integrations
Install requirements-integrations.txt. Provision external asset as operator. Set TWIN_URL (approved HTTPS or loopback), TWIN_ASSET and TWIN_INGEST_TOKEN. Each adapter forwards normalized fields only.
- MQTT: TWIN_MQTT_HOST, PORT, TOPIC (exact), USER, PASSWORD, CA; python -m integrations.mqtt. Broker subscriber ACL/TLS required; no publish. QoS1 duplicate handling; no durable local queue.
- OPC UA: TWIN_OPC_URL, TWIN_OPC_SECURITY (asyncua security string incl SignAndEncrypt and approved client/server certs), USER, PASSWORD, TWIN_OPC_NODES JSON mapping all 5 fields to node IDs. python -m integrations.opcua. Read quality and values, sample every 5s, uses ingestion clock rather than source stamp. Independently validate source timestamp/units before actual deployment.
- ROS 2: source approved ROS distribution, ensure rclpy/std_msgs import and Python env compatibility; TWIN_ROS_TOPIC exact authorized std_msgs/String topic carrying normalized JSON; python -m integrations.ros2. No movement/control publishers. Gazebo examples/twin_lab.sdf is an illustrative static model; not connected to normalized publisher. Build/calibrate ROS bridge separately.
- Influx/Grafana: set INFLUX_ADMIN, INFLUX_PASSWORD, INFLUX_ORG, INFLUX_BUCKET, INFLUX_TOKEN, GRAFANA_PASSWORD; docker compose -f compose.yaml -f compose.observability.yaml up -d. Export via python -m integrations.influx_export with TWIN_VIEW_TOKEN, TWIN_ASSET, INFLUX_URL=http://localhost:8086, token/org/bucket. Grafana localhost:3000, add InfluxDB 2 Flux datasource URL http://influxdb:8086 with dedicated read token; query telemetry filtered tenant/asset and field. Export latest 500 sample snapshot, not durable streaming. Use private buckets per tenant in real deployment. No Grafana provisioning or real service test.
- Optional packages, Docker, Kubernetes, browser visual, hardware, Gazebo, SimPy, PyTorch, MLflow, Influx/Grafana, MQTT, ROS and OPC live paths not verified here.

## Test
python -m unittest discover -s tests -v
python scripts/smoke.py
python scripts/train.py
python -m compileall -q twin scripts integrations
node --check static/app.js
Optional pytest via requirements-dev.txt. 21 tests pass; live HTTP smoke, JS syntax and Python compile pass. CI workflow retrains and tests. No GitHub publication or cloud deployment.
