"""Read-only scalar sample from configured OPC UA nodes. No writes or methods."""
import asyncio,os,json,time
from asyncua import Client
from .common import forward
from twin.engine import FIELDS
async def main():
    nodes=json.loads(os.environ["TWIN_OPC_NODES"])
    if set(nodes)!=set(FIELDS):raise ValueError("map all five fields")
    client=Client(os.environ["TWIN_OPC_URL"])
    # Require signed/encrypted channel, with operator-provisioned cert/key.
    security=os.environ["TWIN_OPC_SECURITY"]
    if "SignAndEncrypt" not in security:raise RuntimeError("encrypted channel required")
    await client.set_security_string(security)
    client.set_user(os.environ["TWIN_OPC_USER"]);client.set_password(os.environ["TWIN_OPC_PASSWORD"])
    async with client:
        while True:
            values={}
            for field,node in nodes.items():
                dv=await client.get_node(node).read_data_value()
                if not dv.StatusCode.is_good():raise RuntimeError("bad source quality")
                values[field]=float(dv.Value.Value)
            await asyncio.to_thread(forward,os.environ["TWIN_ASSET"],{"stamp":int(time.time()),**values})
            await asyncio.sleep(5)
if __name__=="__main__":asyncio.run(main())
