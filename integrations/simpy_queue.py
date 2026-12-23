"""Optional SimPy cross-check of the deterministic queue model."""
import simpy
def simulate(jobs=20,arrival=1.0,service=1.3,workers=2):
    env=simpy.Environment();resource=simpy.Resource(env,capacity=workers);waits=[];finish=[]
    def job(i):
        yield env.timeout(i*arrival);at=env.now
        with resource.request() as request:
            yield request;waits.append(env.now-at);yield env.timeout(service);finish.append(env.now)
    for i in range(jobs):env.process(job(i))
    env.run()
    return {"mean_wait_hours":sum(waits)/jobs,"max_wait_hours":max(waits),"makespan_hours":max(finish)}
if __name__=="__main__":print(simulate())
