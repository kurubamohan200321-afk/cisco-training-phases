import asyncio
import time

from app.services.probe import simulate_device_probe


async def main() -> None:
    device_ids = ["RTR-DEMO-1", "SW-DEMO-2", "SRV-DEMO-3"]

    started = time.perf_counter()
    sequential = []
    for device_id in device_ids:
        sequential.append(await simulate_device_probe(device_id))
    sequential_seconds = time.perf_counter() - started

    started = time.perf_counter()
    concurrent = await asyncio.gather(
        *(simulate_device_probe(device_id) for device_id in device_ids)
    )
    concurrent_seconds = time.perf_counter() - started

    print("Sequential results:", sequential)
    print(f"Sequential elapsed: {sequential_seconds:.3f}s")
    print("Concurrent results:", concurrent)
    print(f"Concurrent elapsed: {concurrent_seconds:.3f}s")


if __name__ == "__main__":
    asyncio.run(main())
