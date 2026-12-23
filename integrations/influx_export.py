"""Export bounded API telemetry to a private InfluxDB 2 bucket."""
import os,httpx
from influxdb_client import InfluxDBClient,Point,WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
asset=os.environ["TWIN_ASSET"];base=os.getenv("TWIN_URL","http://127.0.0.1:8000")
from urllib.parse import urlparse
p=urlparse(base)
if p.scheme!="https" and not(p.scheme=="http" and p.hostname in {"localhost","127.0.0.1"}):raise RuntimeError("HTTPS or loopback required")
with httpx.Client(timeout=10,follow_redirects=False,trust_env=False) as c:
    headers={"Authorization":"Bearer "+os.environ["TWIN_VIEW_TOKEN"]}
    me=c.get(base+"/api/me",headers=headers);me.raise_for_status()
    tenant=me.json()["tenant"]
    r=c.get(base+"/api/assets/"+asset+"/telemetry",headers=headers);r.raise_for_status()
    rows=r.json()
with InfluxDBClient(url=os.environ["INFLUX_URL"],token=os.environ["INFLUX_TOKEN"],org=os.environ["INFLUX_ORG"]) as client:
    with client.write_api(write_options=SYNCHRONOUS) as writer:
        for row in rows:
            point=Point("telemetry").tag("tenant",tenant).tag("asset",asset).time(row["stamp"],WritePrecision.S)
            for k in ("temperature","vibration","pressure","power","load"):point.field(k,float(row[k]))
            writer.write(bucket=os.environ["INFLUX_BUCKET"],record=point)
print("Exported",len(rows),"bounded readings")
