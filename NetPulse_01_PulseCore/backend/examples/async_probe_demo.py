import asyncio,time
from app.probe import simulate_device_probe
async def main():
 ids=["RTR-DEMO-1","SW-DEMO-2","FW-DEMO-3"]
 start=time.perf_counter(); sequential=[await simulate_device_probe(x) for x in ids]; seq=time.perf_counter()-start
 start=time.perf_counter(); concurrent=await asyncio.gather(*(simulate_device_probe(x) for x in ids)); con=time.perf_counter()-start
 print("Sequential:",sequential,f"({seq:.3f}s)"); print("Concurrent:",concurrent,f"({con:.3f}s)")
if __name__=="__main__": asyncio.run(main())
