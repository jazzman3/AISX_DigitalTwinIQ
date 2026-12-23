from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import letter
from pathlib import Path
OUT=Path("output/pdf");OUT.mkdir(parents=True,exist_ok=True)
NAVY=HexColor("#122b43");TEAL=HexColor("#087c83");INK=HexColor("#22394e");MUTED=HexColor("#526a7e");PALE=HexColor("#e2f1f0")
D=[
("Scope and readiness","Deployment environments and qualification",[
("Purpose","DigitalTwinIQ implements a simulation-first industrial command center. It represents the architecture supplied by AISX: physical/virtual asset telemetry -> ingestion -> twin analytics -> agent decision support -> engineering review. No physical control, safe-life certification or maintenance authorization."),
("Local profile","Python 3.12, NumPy, FastAPI, SQLite and browser. Suggested pilot host 2 vCPU/4 GB RAM (not benchmarked), no GPU or external account. Seed four synthetic assets, 48 hourly readings each. Six class profiles available. Localhost only."),
("Optional profile","MQTT and OPC UA read-only adapters, ROS 2 normalized subscription, InfluxDB export/Grafana, SimPy queue cross-check, PyTorch/MLflow experimental training, Docker/Kubernetes manifests and static Gazebo example. Install separately and validate at target."),
("Evidence","21 API/engine tests passed; localhost Uvicorn HTTP smoke, Python compile and JS syntax pass. Actual NumPy ridge trained; 24 held-out trajectories. Browser visual, external integrations, Docker, Kubernetes and live equipment not validated."),
],["Extract","Local smoke","Validate adapters","Release gate"]),
("Architecture and data flow","Implementation of supplied architecture",[
("Source and ingestion","Synthetic generator or authorized external device adapter feeds typed temperature, vibration, pressure, power, load and epoch seconds. MQTT/OPC UA/ROS 2 optional readers normalize upstream values. REST enforces token scope, asset mode, range, order and duplicate constraints."),
("Twin intelligence","Reduced-order thermal and wear dynamics, residual-based anomaly assessment, ridge RUL model for synthetic domain only, hypothetical load scenarios, discrete-event maintenance queue. External data comparable only to illustrative reference, never safe operational limits."),
("Decision and review","Four deterministic stages: monitor, diagnostics, prediction and maintenance. Store latest assessment, pending review and audit metadata. Separate reviewer accepts/rejects advisory; no work order execution or actuator command."),
("Persistence and monitoring","SQLite transactions, bounded latest 500 readings, run history and dashboard 5-second optional refresh. Optional bounded Influx export and Grafana visualization; no continuous historian or guaranteed real-time stream."),
],["Asset / IoT","Read-only ingestion","Twin + analytics","Human review"]),
("Windows installation","VS Code and PowerShell",[
("Extract","Unzip AISX_DigitalTwinIQ_v1.0.0.zip; open inner AISX_DigitalTwinIQ directory in VS Code. Open Terminal > New Terminal (PowerShell), python --version. Python 3.12 recommended."),
("Commands","python -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n.\\.venv\\Scripts\\python.exe scripts/demo.py"),
("Connect","Visit http://127.0.0.1:8000; copy printed operator token privately and click Connect. Four seeded assets appear. Select P-204, view trend, analyze and inspect review ID. Use separate reviewer credential for decision."),
("Stop and restart","Ctrl+C stops Uvicorn. Demo uses fresh random DB and token per run unless explicitly configured. Stable TWIN_DB and token values permit persistence. Never commit state or credentials; run on trusted device. If port occupied, stop only your own process."),
],["Extract","Install","Launch","Connect"]),
("Linux and macOS","Native environment and smoke test",[
("Commands","python3 -m venv .venv\n.venv/bin/python -m pip install -r requirements.txt\n.venv/bin/python scripts/demo.py"),
("Verification","curl --fail http://127.0.0.1:8000/health\nExpected status ok, mode advisory-only, synthetic-ridge-v1. /openapi.json schema; strict CSP may prevent Swagger UI. Use HTTP client or dashboard."),
("Live smoke","python scripts/smoke.py starts temporary localhost Uvicorn using isolated DB and generated test credential. Verify HTML, seeded fleet, analysis and three scenarios. Original smoke passed; browser JS syntax passed but interactive browser not exercised."),
("Troubleshooting","Check working directory contains twin/app.py and models/synthetic_ridge.json. Activate correct environment. Use python -m unittest discover -s tests -v. Do not bind publicly or expose test credentials."),
],["Virtualenv","Uvicorn","Health","Test"]),
("Identity and data configuration","Roles, schema and boundaries",[
("Secrets","TWIN_TOKENS is JSON mapping unique random token (>=32 chars) to tenant, actor, role. Generate with secrets.token_urlsafe(32). Roles: operator registers/ingests/analyzes/scenarios; reviewer accepts/rejects; viewer reads; ingest appends external only. Exact actor separation required."),
("Runtime","TWIN_DB default state/twin.db, TWIN_SEED=1 seeds empty operator tenants; set 0 for external pilot. Startup fails on invalid/placeholder tokens. Use stable DB path and approved secret manager, not committed .env. Static tokens rotate via restart; no OIDC."),
("Telemetry schema","stamp UTC epoch seconds; temperature C, vibration mm/s, pressure generic demo units, power kW, load fraction. Range checks illustrative, not OEM limits. Reject future >300 s, contradictory duplicate, out-of-order. Exact duplicate accepted idempotently."),
("Security edge","TLS, authentication federation, upstream body size (app 64 KiB after buffering), rate/concurrency limits, least privilege, network isolation, encryption, private backups and logs. Ingest credential is tenant-scoped, not per-device; add per-device ACL before production."),
],["Secret map","Tenant / role","Validate payload","Persist"]),
("Simulation and model setup","Reproducible training and methodology",[
("Simulation","Six generic profiles (pump, compressor, turbine, robot joint surrogate, conveyor, transformer). First-order thermal equilibrium, exponential relaxation, linear wear increments scaled by squared load. Sensor noise seeded. Failure boundary wear >=1 is mathematical, not verified physical failure."),
("Train benchmark","python scripts/train.py regenerates models/synthetic_ridge.json and evidence/benchmark.json. 120 trajectories, every fifth entirely held out. Features based on temperature, vibration, pressure, power and load relative to class reference. No use of hidden wear as feature."),
("Observed evaluation","3,564 train rows / 806 test rows; 96 / 24 trajectories. Ridge MAE 7.898 h, RMSE 9.775 h; median baseline MAE 28.719 h, RMSE 34.413 h. 24-hour threshold precision 0.916, recall 0.828; baseline predicts zero positive cases."),
("Model limits","Residual p90 15.85 simulated hours is descriptive test error, not a calibrated confidence band. RUL withheld for external assets or features >5 training standard deviations. No model promotion from real data without domain validation, grouped/time splits, drift and uncertainty assessment."),
],["Generate trajectories","Train ridge","Holdout comparison","Register JSON"]),
("Optional ML and process simulation","PyTorch, MLflow and SimPy",[
("PyTorch experiment","pip install -r requirements-ml.txt; python scripts/train_torch.py. Optional MLP on same synthetic group split, 200 epochs, seeded training, JSON weights and separate experiment metrics. It does not replace ridge serving. PyTorch unavailable locally; run in approved environment."),
("MLflow","Set MLFLOW_TRACKING_URI to approved tracker and run training script. Logs parameters, MAE/RMSE and JSON artifact; configure tracker authentication, artifact storage and retention. No external MLflow execution validated. Do not transmit sensitive data."),
("Queue simulation","API /api/queue models deterministic arrivals, service duration and parallel workers with a heap. Optional pip install -r requirements-integrations.txt; python -m integrations.simpy_queue cross-checks same default model via SimPy Resource. SimPy not installed locally."),
("Model release gates","Version dataset generator, seed, dependencies and holdout IDs. Compare against simple baselines; verify reproducibility, class and operating regime performance. Require independent reliability engineering approval and calibration against observational data before real decisions."),
],["Experiment","Holdout metrics","Track artifact","Review promotion"]),
("MQTT integration","Read-only telemetry consumer",[
("Provision","Install requirements-integrations.txt. Register external asset as operator. Set TWIN_URL (approved HTTPS or localhost), TWIN_ASSET and TWIN_INGEST_TOKEN. Use tenant-specific credential. Broker must enforce read-only exact topic subscription, TLS and certificate validation."),
("Connector configuration","Set TWIN_MQTT_HOST, TWIN_MQTT_PORT (default 8883), TWIN_MQTT_TOPIC (no wildcards), TWIN_MQTT_USER, TWIN_MQTT_PASSWORD and TWIN_MQTT_CA. Run python -m integrations.mqtt."),
("Message format","Publish only from authorized upstream simulator/device: JSON with stamp, temperature, vibration, pressure, power, load. Adapter rejects >8192 bytes and wrong topics; forwards to API. QoS1 may repeat; same timestamp and values idempotent. No publish or control commands from adapter."),
("Acceptance","Use isolated synthetic producer and broker. Verify accepted sample, repeated identical, changed duplicate, invalid values, wrong tenant and source outage. No durable spool or delivery guarantee; implement backpressure, replay and timestamps before actual device use."),
],["Publisher","TLS broker","Read-only subscriber","Telemetry API"]),
("OPC UA integration","Read-only industrial data",[
("Safety boundary","Do not grant write, method-call or PLC command privileges. Provision explicit read-only account in test network. Data owner maps units, clock and device identity. Real industrial network access needs independent security and safety approval."),
("Configuration","TWIN_OPC_URL, TWIN_OPC_USER, TWIN_OPC_PASSWORD, TWIN_OPC_SECURITY (asyncua security string with SignAndEncrypt, approved certificates/key and endpoint trust), TWIN_OPC_NODES JSON mapping all five fields to authorized scalar node IDs. Use TWIN_ASSET and API variables."),
("Launch","python -m integrations.opcua. Reads five node values and rejects bad StatusCode; samples every 5 seconds, uses local ingestion timestamp (not source timestamp). Verify conversion and timestamp provenance; no writes or method calls."),
("Acceptance","Test local simulated OPC server, certificate rejection, bad quality, stale readings, source outage, correct units and network segregation. Real OPC/MQTT services not exercised. Production requires synchronized source timestamps, durable ingest, authenticated device IDs and review."),
],["Approved nodes","Encrypted read","Normalize","Ingest"]),
("ROS 2 and Gazebo","Robotics telemetry path",[
("Prerequisites","Use approved ROS 2 distribution and matching Python environment; source setup.bash, ensure rclpy/std_msgs available. Run in isolated ROS domain and enforce network/DDS security. This adapter subscribes only, never publishes motion or control."),
("Adapter","Normalize telemetry in separate upstream robot/simulation component into std_msgs/String JSON with five fields + stamp. Set TWIN_ROS_TOPIC, TWIN_ASSET, TWIN_INGEST_TOKEN and TWIN_URL. Run python -m integrations.ros2."),
("Gazebo sample","examples/twin_lab.sdf is a static cylinder visualization, not calibrated robot or equipment dynamics. Open via compatible Gazebo Sim (e.g. gz sim examples/twin_lab.sdf). No sensor publisher or ros_gz bridge configured. Build approved normalized publisher separately."),
("Validation","Confirm message schema/units, QoS compatibility, domain isolation, timestamps, no actuator access, loss/duplicate handling and simulation repeatability. Use RoboIQ for detailed robot behavior validation. ROS 2 / Gazebo not available here."),
],["Gazebo / robot","Normalized ROS topic","Subscriber","API"]),
("InfluxDB and Grafana","Time-series export and visualization",[
("Setup","Optional Compose observability overlay uses InfluxDB 2.7 and Grafana, loopback ports 8086 and 3000. Set INFLUX_ADMIN, INFLUX_PASSWORD, INFLUX_ORG, INFLUX_BUCKET, INFLUX_TOKEN, GRAFANA_PASSWORD privately. docker compose -f compose.yaml -f compose.observability.yaml up -d."),
("Export","Install requirements-integrations.txt. Configure TWIN_VIEW_TOKEN, TWIN_ASSET, TWIN_URL, INFLUX_URL, INFLUX_TOKEN, INFLUX_ORG, INFLUX_BUCKET. Run python -m integrations.influx_export; writes latest <=500 timestamped points, tags tenant/asset, fields five sensors."),
("Grafana","Open localhost:3000, configure InfluxDB Flux datasource: http://influxdb:8086 inside Compose, org/bucket, dedicated read-only token. Query measurement telemetry, filter tenant/asset and field (temperature, vibration, pressure, power or load). Create time-series panel; no provisioned dashboard."),
("Acceptance","Verify exported values and timestamps, duplicate export semantics, retention and datasource authorization. Use separate buckets per tenant for real export; tags alone not ACL. Snapshot exporter not continuous streaming or guaranteed delivery; no Influx/Grafana service tested."),
],["API history","Influx export","Private bucket","Grafana"]),
("Docker deployment","Container runtime and persistent state",[
("Local","Copy .env.example to .env, replace placeholders, choose TWIN_SEED. docker compose up --build -d; docker compose ps; docker compose logs --tail 50 digitaltwiniq. Browse localhost:8000. Image non-root UID 10001, loopback port, dropped capabilities and named state volume."),
("Data","Default container TWIN_DB=/app/state/twin.db. Local DB separate from Docker. docker compose down retains volume; never down -v unless authorized deletion. Validate ownership and backups. Optional integrations run separate process with extra dependencies."),
("Edge","For pilot use approved TLS reverse proxy, private identity service, rate/size limits, secrets manager and network allowlist. No publicly exposed demo. Pin validated image digest, dependency lock, SBOM, scanning and review. Docker runtime not executed here."),
("Restore","Stop service; create consistent SQLite backup or use sqlite3 backup API. Restore into isolated volume and validate fleet, reports, approvals and audit before cutover. No migration tooling; retain compatible image/db backup and tested rollback plan."),
],["Image","Compose","Private service","Backup"]),
("Kubernetes pilot","Private workload and storage",[
("Prerequisites","Approved cluster, private registry image/digest, namespace, Secret digitaltwiniq-config (TWIN_TOKENS/TWIN_SEED) and PVC digitaltwiniq-data writable by UID/GID 10001. k8s/deployment.yaml starts 1 replica Recreate for SQLite; ClusterIP only."),
("Deploy","kubectl -n digitaltwiniq apply -f k8s/deployment.yaml\nkubectl -n digitaltwiniq rollout status deployment/digitaltwiniq\nkubectl -n digitaltwiniq port-forward svc/digitaltwiniq 8000:8000"),
("Production controls","Add NetworkPolicy, ingress TLS/identity, resource metrics, secret rotation, backup restore and external durable storage. No multi-replica SQLite support or automatic scale. Use external resilient store/stream before scale-out. Test DB locking and throughput."),
("Rollback","Drain and pause ingest; retain prior digest and backup. kubectl rollout undo only if schema compatible; otherwise restore isolated DB with prior artifact. Verify health, authorization and scenario smoke. Cluster not exercised."),
],["Registry","Private workload","ClusterIP","Verify"]),
("API and release acceptance","Functional and security tests",[
("REST contract","GET /health and openapi.json public; API bearer token required. GET /api/assets, /api/assets/{id}/telemetry, /api/benchmark, /api/runs, /api/runs/{id}, /api/reviews, /api/audit. POST assets/telemetry/analyze/scenarios, queue and reviews as authorized. 401/403/404/409/422 errors documented in README."),
("Test","python -m unittest discover -s tests -v\npython scripts/smoke.py\npython scripts/train.py\npython -m compileall -q twin scripts integrations\nnode --check static/app.js"),
("Results","21 tests passed including tenant scope, duplicate/order, external RUL suppression, scenario isolation, review finality, model/baseline and split. Live localhost smoke passed. CI installs pytest, retrains, tests, uploads JSON benchmark. Pytest runner unavailable locally."),
("Gate","Confirm GUI, adapter data quality, actual model validation, safety/authorization, queue durability, metrics, performance and recovery, dependency security, private network and accountable engineer review. Do not claim production-ready physical predictions or real-time guarantees."),
],["Train","Test","Adapter pilot","Release gate"]),
("Deployment handoff","Use cases, ownership and references",[
("Demonstrate","Oil/gas: synthetic pump wear, run analysis and review. Manufacturing/logistics: queue one vs two workers; compare hypothetical delays. Power: generic turbine/transformer scenarios. Robotics: normalized ROS adapter test. Aerospace: synthetic reliability study, no actual aircraft data or authorization."),
("Handoff","Record source package/hash, model version/seed, host, data path, role owners, integration approvals, test/evidence IDs, findings, rollback and sign-off. Keep safety engineer and cyber owner separate from operator. No actual SLA or compliance certification."),
("References","MQTT: https://eclipse.dev/paho/clients/python/docs/\nOPC UA: https://github.com/FreeOpcUa/opcua-asyncio\nInfluxDB: https://docs.influxdata.com/influxdb/v2/\nROS: https://docs.ros.org/\nSimPy: https://simpy.readthedocs.io/\nPyTorch: https://pytorch.org/docs/"),
("Next release","Replace generic profiles with calibrated class models, timestamped historian datasets, uncertainty checks, physical validation, durable stream, per-device authorization and audited advisory integrations. Keep actual control out of this platform."),
],["Pilot","Evidence","Review","Handoff"]),
]
O=[
("Operating scope","Roles and industrial safety boundary",[
("Purpose","DigitalTwinIQ organizes monitoring, simulation, predictive analytics and engineering review for synthetic industrial assets. It is advisory only. No real equipment control, authorized operational limits, certified maintenance schedules or actual remaining-life forecasts."),
("Operator","Register asset, inspect readings, run analysis and scenarios, record findings. Viewer reads charts, runs, audit and benchmark; ingest role appends external readings only. Reviewer independently accepts or rejects a stored advisory; no external action."),
("Administrator","Configure token identities, database, approved adapters, backups, access and monitoring. Keep demo synthetic and private. For physical pilots require asset owner, reliability engineer, cybersecurity and safety owner approval."),
("Evidence status","21 tests pass, live localhost HTTP smoke pass, model synthetic benchmark verified. Optional integrations and browser interaction require target validation. Never present demonstration stress or RUL as OEM alarm, safe life or measured uptime."),
],["Operator","Analytics","Reviewer","Govern"]),
("Daily readiness","Start-of-shift and close procedures",[
("Start","Check /health status and model version. Connect expected tenant, confirm expected asset modes and freshness. Verify benign synthetic telemetry and benchmark, review pending advisories. For external pilot confirm source units, timestamps, connection status and isolation independently."),
("During operation","Refresh fleet; optional 5-second polling. Inspect latest sample and historical chart, not just status. Rerun analysis after new data; prior runs stay snapshots. Assess evidence and obtain independent review; no automated alarms or maintenance execution."),
("Close","Record unresolved findings, review IDs, simulation parameters, model/version and incident owner. Disconnect browser and secure tokens. Back up consistent DB and check restore process; do not copy open DB without backup API."),
("Stop criteria","Stop ingest/decision use if data stale, timestamps invalid, units unknown, wrong tenant, model drift, suspicious access, safety alarm or unexpected output. Escalate to asset owner. Never bypass independent engineering and safety procedures."),
],["Readiness","Inspect","Review","Handoff"]),
("Asset command center","Dashboard and access",[
("Connect","Open approved local/private URL; enter operator/viewer/reviewer token. Fleet cards show asset ID, class, label, synthetic or external mode and freshness. Four seeded assets P-204 pump, C-301 compressor, GT-101 turbine, R-402 robot joint surrogate."),
("Inspect","Select asset. Latest assessment displays condition, RUL proxy (if eligible), stress index. Metric dropdown plots temperature, vibration, pressure, power or load against chronological sample index (not evenly timed axes); latest 500 entries."),
("Register","Operator enters ID, label, class and mode. Choose external for real read-only ingest, synthetic for fictional cases only. No edit/delete UI; IDs unique within tenant. Generic profiles include conveyor and transformer."),
("Snapshot","Refresh or enable polling. Current fleet derives assessment from latest sample; Analyze persists snapshot and pending review. A newer reading does not update prior stored run. Audit and runs tab can inspect previous scenario/assessment IDs."),
],["Connect","Select asset","Inspect trend","Analyze"]),
("Telemetry operations","Source quality and validation",[
("Input","Select asset, enter temperature C, vibration mm/s, pressure generic demo units, power kW, load fraction. Add current reading timestamps current epoch second. Synthetic values only, not real calibration. Optional adapters can ingest normalized data for external asset."),
("Validation","Temperature -80 to 600 C, vibration 0-100 mm/s, pressure >0 to 10,000 demo units, power 0-100,000 kW, load .1-1.5. These are engineering demo input bounds, not safe physical operating ranges. Future >300 s rejected."),
("Ordering","Exact duplicate timestamp+value returns duplicate; conflicting same timestamp and older-than-latest return 409. No historical backfill or correction endpoint. Two readings in same second may conflict; source owner handles ordering/replay. Latest older than 7200 seconds marked stale."),
("Quality","Source timestamps and units must be independently validated. OPC reader uses ingestion clock and good quality status; MQTT/ROS input stamps supplied upstream. Polling not a guaranteed real-time feed. Missing or stale telemetry is not evidence of healthy equipment."),
],["Read source","Validate","Persist","Refresh"]),
("Twin physics and anomaly assessment","Understand model outputs",[
("Model","Reduced-order synthetic first-order thermal relaxation toward load/wear-dependent equilibrium. Wear grows with squared relative load; vibration/pressure/power vary with wear plus seeded noise. Generic class profiles, not engineering-calibrated physics."),
("Stress","Reference residuals: thermal deviation /12, relative vibration deviation /0.8, relative pressure drop /0.12, relative power increase /0.12. Max positive residual is stress index; >=1 elevated, >=0.6 watch, otherwise nominal. All thresholds are synthetic reference conventions."),
("Diagnostics","Drivers with residual >=0.6 generate possible thermal, mechanical, flow/sensor or efficiency hypotheses. No confirmed root cause. No control instruction. Do not infer safety from values below threshold."),
("Interpretation","Use latest readings, source freshness, sensor accuracy and independent engineering review. Compare trajectories and model residuals; if real asset differs from generic profile, do not use benchmark or stress as operational threshold. External models must be calibrated separately."),
],["Sensor values","Reference residuals","Condition label","Engineer review"]),
("Predictive model and RUL","Benchmark interpretation and uncertainty",[
("Training","120 full synthetic equipment trajectories generated for six class profiles. 96 train / 24 test with entire trajectory split; 3564 / 806 rows. Ridge fitted to five normalized sensor/load features; labels from synthetic wear threshold, hidden wear not input."),
("Results","Ridge MAE 7.898 h vs training median 28.719 h; RMSE 9.775 vs 34.413 h. Precision 0.916 and recall 0.828 for simulated RUL <=24h; TP164, FP15, FN34. Baseline predicts zero positives, misses all 198 simulated positives."),
("Uncertainty","P90 absolute test error 15.85 simulated hours, descriptive only. Not a prediction interval or calibrated confidence level. RUL withheld on external assets and standardized features beyond magnitude 5. Input/noise assumptions create optimistic synthetic performance."),
("Use","Open Model Benchmark and Load benchmark. Present model metrics as reproducible simulation artifact. Never represent them as observed field accuracy, actual maintenance deadline or hours safe to operate. Real labels, grouped/time splits, calibration and independent approval needed."),
],["Synthetic data","Train","Holdout evaluation","Review"]),
("Decision support stages","Four deterministic agent roles",[
("Monitor","Asset condition, freshness, reference deviations. Data owner confirms input timestamp, unit, quality and class. No independent LLM calls."),
("Diagnostics and prediction","Diagnostic hypotheses derived from residual drivers. RUL model on synthetic data only; external data withheld. Prediction uncertainty shown as heldout error summary, not physical confidence interval."),
("Maintenance","Stage suggests engineering review for deviations, observation otherwise. Click Analyze asset to persist assessment and create pending review. Repeated analyses create separate reviews; UI does not deduplicate. No scheduling, physical commands, CMMS write or labor/parts optimization."),
("Acceptance","Reviewer inspects stored run, verifies data and limitations, accepts or rejects advisory with independent role. Acceptance records decision only. Route authorized actions through separate validated enterprise system and plant procedure."),
],["Monitor","Diagnose","Predict","Recommend"]),
("Scenario laboratory","What-if analysis and objective comparison",[
("Setup","Choose asset in command center then Scenario laboratory. Set simulated hours 2-250, initial wear 0-.99, rate .001-.02. Run comparison. All three load cases .65/.8/1.0 start same hypothetical wear and rate; not inferred from actual equipment state."),
("Outputs","Chart plots hypothetical wear over model hours; failed steps count wear >=1. Energy proxy sums simulated kW over hourly steps, output proxy hours*load. Objective = output proxy - 0.02*energy proxy - 5*failed steps. Weights arbitrary."),
("Interpret","Highest objective is best only within this fictional set and objective; no optimal physical setpoint, permitted operating envelope or procedure. Compare sensitivity and assumptions, never modify equipment based on output."),
("Isolation","Scenario run stores inputs/results separately; no changes to measured telemetry. Operator can view run ID in history. Verify that before/after telemetry is identical; included test passed."),
],["Hypothetical state","Three load cases","Compare objective","Review findings"]),
("Maintenance queue simulation","Discrete-event capacity study",[
("Scenario","Manufacturing maintenance desk receives jobs with fixed arrival interval and service time. Queue API models deterministic FCFS scheduling with identical workers. Inputs jobs 1-1000, arrival/service positive up to 100 hours, workers 1-20."),
("Run","In scenario laboratory set jobs=20, arrival=1, service=1.3, workers=1. Compare workers=2, same values. Inspect mean/max wait and makespan (hours). This is fictional queue, not a staff recommendation or actual labor optimization."),
("Interpret","One worker accumulates backlog when service exceeds arrival spacing. Two workers reduce simulated waiting. No shifts, priorities, parts, breakdowns or stochastic dispatch. Model is deliberately simple and separately tested."),
("Optional SimPy","Run python -m integrations.simpy_queue after installing extra dependencies to cross-check default scenario. Compare outputs to API. Use validated arrival/service distributions, resource constraints and calibration before deploying enterprise planning."),
],["Jobs arrive","Resource queue","Service","Wait metrics"]),
("Engineering review and audit","Independent human decision",[
("Request","Operator analyzes selected asset. Result includes run ID and pending review ID. Record identifiers, latest source timestamp and model version. No automatic work order or actuator command."),
("Review","Open second browser tab and Connect reviewer credential. Engineering review > Refresh; select review ID and inspect run (opens Run history). Return to Engineering review and accept or reject. Same actor or cross tenant denied; final review cannot be changed."),
("Audit","Run history and audit shows latest 100 runs and 200 event records. Entries have tenant, actor, timestamp, kind/ref. Data persists in SQLite, not tamper-proof. Review state accepted_advisory/rejected_advisory; no physical action."),
("Governance","For actual customer use store independent technical rationale, approvals and controlled evidence in authorized system; no rationale text field, immutable chain or compliance certification delivered. Do not use demo approval as actual industrial authority."),
],["Analysis snapshot","Pending","Independent decision","Audit"]),
("Use case: oil and gas","Synthetic pump and compressor reliability",[
("Scenario","P-204 seeded pump, C-301 compressor. Demonstrate telemetry trends representing wear and deviation on fictional assets. Values are not OEM specs or instructions for a real refinery."),
("Workflow","Select P-204 and inspect vibration trend, freshness and condition; run decision support and review hypotheses. Compare three hypothetical load cases with same initial wear/rate. Reviewer inspects and records advisory acceptance/rejection."),
("Acceptance","Four seeded cards, 48 historical readings per asset, condition and RUL shown only in synthetic mode; scenario isolated; independent reviewer; audit event recorded. Verify RUL suppressed for separately registered external asset."),
("Potential value","Illustrates asset reliability workflow and engineering interpretation. Actual downtime savings, lead time and false alarm rate must use approved historical failures, baseline, prospective pilot and safety review. No control or maintenance instructions."),
],["Inspect pump","Analyze","Compare scenarios","Review"]),
("Use case: manufacturing and logistics","Queues and conveyor class",[
("Scenario","Register synthetic conveyor profile and manually add simulated readings; use selected metrics to explore asset deviation. Separately compare maintenance queue scenarios (one versus two workers) for fictional service times/arrivals."),
("Workflow","Use asset registration, add sample, run analysis, then queue simulation. Assess how queue delay changes while holding other inputs constant. Review analysis with separate token. No actual scheduling or procurement integration."),
("Acceptance","Queue model changes wait reproducibly; no negative delay; scenario and queue do not mutate telemetry. Review documented condition limitations and record synthetic baseline. Actual shift and resource constraints must be modeled separately."),
("Potential integration","DataFlowIQ could deliver validated telemetry/event data, EnergyAssetIQ could handle maintenance planning and inventory, and ProcessIQ could mine cycle times. These are proposed API integrations, not part of this repository."),
],["Conveyor","Sample","Queue comparison","Engineer"]),
("Use case: power and robotics","Renewable, utility and robotic demonstrations",[
("Power","Select turbine GT-101; or add synthetic transformer class. Compare temperature/power and load-dependent wear scenarios. Reference pressure is generic, including transformer; not electrical engineering physics. No recommended settings."),
("Robotics","R-402 robot surrogate has generic sensors, not actual joint kinematics. For isolated ROS test, register external robot, send normalized std_msgs/String samples from approved simulator, view history; RUL unavailable. Gazebo sample static geometry only."),
("Aerospace / government","Use fictional asset life trajectories for reliability demonstration and benchmark. No real flight hardware, safety certification, CUI or operational advice. Independent qualification required for any real aviation, government or regulated environment."),
("Acceptance","Correct class and source, telemetry provenance, no motion or device command, external RUL disabled, scenario differences reproducible. RoboIQ and EnergyAssetIQ are separate existing apps; no repository changes."),
],["Synthetic asset","Read-only telemetry","Model scenario","Review"]),
("Monitoring and operational metrics","Evaluation plan and system limitations",[
("Application","Fleet cards reflect latest sample and stress label; no actual availability or downtime measure. Audit and review status are basic traceability. Optional Grafana shows bounded exported sensor series; no automatic alerting or SLA."),
("Pilot measures","Measure ingest throughput, duplicate/out-of-order rate, freshness, latency and backlog. Model metrics: MAE/RMSE, lead time, recall, precision, false alarms, calibration and class/condition coverage on actual labeled data. Separate synthetic from field metrics."),
("Model lifecycle","Re-run train.py for reproducibility; compare locked baseline and recorded split. Optional experiment train_torch.py independent; no promotion automation. Retain model hash, dataset version, limitations and acceptance. Never fit on held-out evaluation or report in-sample result as field accuracy."),
("Operations","SQLite single-node, every operation serialized. Monitor disk growth, DB lock, source loss, auth failure and rate limits at edge. No durable MQTT replay, automated retention or distributed workers. Use platform/AgentOpsIQ integration later after testing."),
],["Measure","Compare baseline","Investigate","Improve"]),
("Incidents and troubleshooting","Containment, recovery and references",[
("Access and data","401: check token; 403: role; 404: tenant asset/run; 409: duplicate conflict, out-of-order, missing telemetry or final review; 422: schema/range/future. Fix source, don't change values to evade validation. If chart stale refresh correct asset and inspect timestamp."),
("Connector outage","Check read-only credentials, certificates, endpoint, source quality, normalized units and network policy. Pause decisions on stale/incomplete data. Do not retry indefinitely or grant write/control permission to recover. Escalate to adapter owner."),
("Incident and backup","Suspected leak/wrong tenant: isolate service, rotate credentials with restart, notify security owner. Preserve minimal run/audit IDs. Back up consistent SQLite DB; restore isolated and verify fleet, reviews and tests. Use known-good image and model; no schema migration framework."),
("References","MQTT: https://eclipse.dev/paho/clients/python/docs/\nOPC UA: https://github.com/FreeOpcUa/opcua-asyncio\nROS: https://docs.ros.org/\nInfluxDB: https://docs.influxdata.com/influxdb/v2/\nSimPy: https://simpy.readthedocs.io/"),
],["Detect","Contain","Recover","Verify"]),
]
def render(name,kind,pages):
    c=canvas.Canvas(str(OUT/name),pagesize=letter);c.setTitle("AISX DigitalTwinIQ | "+kind);c.setAuthor("AISX LLC | Engineering reference")
    W,H=letter
    def header(page,title,sub):
        c.setFillColor(NAVY);c.rect(0,H-108,W,108,fill=1,stroke=0)
        c.setFillColor(HexColor("#65DFCF"));c.setFont("Helvetica-Bold",12);c.drawString(44,H-29,"AISX  /  DIGITALTWINIQ")
        c.setFillColor(white);c.setFont("Helvetica-Bold",22);c.drawString(44,H-61,title)
        c.setFont("Helvetica",11);c.setFillColor(HexColor("#CFDFEA"));c.drawString(44,H-84,sub)
        c.setFillColor(MUTED);c.setFont("Helvetica",9);c.drawString(44,27,"DigitalTwinIQ v1.0.0   |   "+kind+"   |   Dec 2026")
        c.drawRightString(W-44,27,f"{page:02d} / {len(pages)+2:02d}")
        c.setStrokeColor(HexColor("#D4E1E8"));c.line(44,43,W-44,43)
    def para(txt,x,y,w,font="Helvetica",size=11,leading=15):
        c.setFont(font,size);c.setFillColor(INK)
        for line in txt.split("\n"):
            for segment in simpleSplit(line,font,size,w):c.drawString(x,y,segment);y-=leading
        return y
    header(1,kind,"Industrial Digital Twin & Predictive Intelligence")
    c.setFillColor(TEAL);c.roundRect(44,555,W-88,92,10,fill=1,stroke=0)
    c.setFillColor(white);c.setFont("Helvetica-Bold",25);c.drawString(62,608,"From telemetry to insight")
    c.setFont("Helvetica",12);c.drawString(62,580,"Simulation  /  Prediction  /  Review  /  Industrial intelligence")
    y=511
    for h,t in [("Audience","Roman Jazmin / AISX LLC. Reliability engineers, operators, platform administrators and portfolio reviewers."),("Release scope","Version 1.0.0: tested simulation-first engineering reference. Synthetic predictions and what-if models are not physical safety or maintenance authorization."),("Reading path","Follow numbered sections, exercise the synthetic workflows, then validate target integrations and obtain independent release approval."),("Companion package","AISX_DigitalTwinIQ_v1.0.0.zip; deployment and operational manuals. Training model, benchmarking evidence and test logs included.")]:
        c.setFont("Helvetica-Bold",13);c.setFillColor(TEAL);c.drawString(44,y,h);y=para(t,44,y-22,W-88,size=12,leading=17)-26
    c.showPage()
    header(2,"Contents",kind+" | Sequential workflows and reference")
    y=652
    for i,(title,sub,_,__) in enumerate(pages,3):
        c.setFillColor(TEAL);c.setFont("Helvetica-Bold",11);c.drawString(44,y,f"{i:02}")
        c.setFillColor(INK);c.setFont("Helvetica-Bold",11);c.drawString(78,y,title)
        c.setFont("Helvetica",9);c.setFillColor(MUTED);c.drawString(78,y-13,sub)
        y-=36
    c.showPage()
    for i,(title,sub,sections,flow) in enumerate(pages,3):
        header(i,title,sub);top=655;bw=(W-88-3*15)/4;x=44
        for j,label in enumerate(flow):
            c.setFillColor(PALE);c.setStrokeColor(TEAL);c.roundRect(x,top-44,bw,44,7,fill=1,stroke=1)
            lines=simpleSplit(label,"Helvetica-Bold",9,bw-12);c.setFillColor(NAVY);c.setFont("Helvetica-Bold",9);yy=top-21+((len(lines)-1)*5)
            for line in lines:c.drawCentredString(x+bw/2,yy,line);yy-=11
            if j<3:
                a=x+bw+2;c.setStrokeColor(TEAL);c.line(a,top-22,a+10,top-22);c.line(a+6,top-18,a+10,top-22);c.line(a+6,top-26,a+10,top-22)
            x+=bw+15
        y=584
        for h,t in sections:
            c.setFillColor(TEAL);c.setFont("Helvetica-Bold",12);c.drawString(44,y,h)
            y=para(t,44,y-20,W-88)-20
        assert y>52,(kind,title,y)
        if title in {"Simulation and model setup","Predictive model and RUL"} and y>170:
            c.setFillColor(TEAL);c.setFont("Helvetica-Bold",11);c.drawString(44,153,"Held-out synthetic MAE (hours) - lower is better")
            for j,(label,val,color) in enumerate([("Ridge",7.898,TEAL),("Median baseline",28.719,HexColor("#8ca1b0"))]):
                yy=131-j*29;c.setFillColor(INK);c.setFont("Helvetica",10);c.drawString(44,yy+3,label)
                c.setFillColor(color);c.roundRect(153,yy-2,val/30*328,15,4,stroke=0,fill=1)
                c.setFillColor(INK);c.drawString(160+val/30*328,yy+2,f"{val:.3f}")
            c.setFont("Helvetica",9);c.setFillColor(MUTED);c.drawString(44,73,"24 held-out trajectories; simulated hours, not field performance.")
        if title=="Architecture and data flow" and y>210:
            c.setFillColor(TEAL);c.setFont("Helvetica-Bold",11);c.drawString(44,195,"Analytics and decision support")
            labels=["Physics / scenarios","Anomaly / monitoring","Failure / RUL"]
            for j,label in enumerate(labels):
                x=44+j*177;c.setFillColor(PALE);c.roundRect(x,145,166,29,6,fill=1,stroke=0);c.setFillColor(INK);c.setFont("Helvetica-Bold",10);c.drawCentredString(x+83,156,label)
                c.setStrokeColor(TEAL);c.line(x+83,145,x+83,131)
            c.line(127,131,481,131);c.line(304,131,304,116)
            c.setFillColor(NAVY);c.roundRect(194,87,220,29,5,fill=1,stroke=0);c.setFillColor(white);c.setFont("Helvetica-Bold",10);c.drawCentredString(304,98,"Agent stages + engineering review")
            c.setFillColor(MUTED);c.setFont("Helvetica",9);c.drawCentredString(304,68,"Advisory only. No equipment control or safe-life claim.")
        c.showPage()
    c.save()
render("AISX_DigitalTwinIQ_Deployment_Manual.pdf","Deployment Manual",D)
render("AISX_DigitalTwinIQ_Operational_Manual.pdf","Operational Manual",O)
