"""Read-only subscriber to one explicitly provisioned MQTT telemetry topic."""
import os,json
import paho.mqtt.client as mqtt
from .common import forward
topic=os.environ["TWIN_MQTT_TOPIC"];asset=os.environ["TWIN_ASSET"]
if "+" in topic or "#" in topic:raise RuntimeError("exact topic required")
def connected(client,userdata,flags,reason_code,properties):
    if reason_code==0:client.subscribe(topic,qos=1)
def received(client,userdata,msg):
    if msg.topic!=topic or len(msg.payload)>8192:return
    try:forward(asset,json.loads(msg.payload))
    except Exception as e:print("ingestion rejected:",type(e).__name__,flush=True)
c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
c.username_pw_set(os.environ["TWIN_MQTT_USER"],os.environ["TWIN_MQTT_PASSWORD"])
c.tls_set(ca_certs=os.environ["TWIN_MQTT_CA"])
c.on_connect=connected;c.on_message=received
c.connect(os.environ["TWIN_MQTT_HOST"],int(os.getenv("TWIN_MQTT_PORT","8883")),60)
c.loop_forever()
