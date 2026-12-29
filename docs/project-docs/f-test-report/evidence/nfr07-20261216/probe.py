"""Temporary diagnostic server for the isolated load database only."""

import asyncio
import sys
import traceback
from datetime import UTC, datetime

import anyio
import uvicorn

from app.core.db import get_engine
from app.main import create_app


async def sample(limiter):
    with open(f"/tmp/ff75-{limiter.total_tokens}.tsv", "w") as output:
        print("utc\tlimit\tbusy\tqueued\tchecked_out\tpool_waiters", file=output)
        while True:
            stats = limiter.statistics()
            waiting = sum(
                any(
                    frame.name == "_do_get" and "sqlalchemy/pool" in frame.filename
                    for frame in traceback.extract_stack(top)
                )
                for top in sys._current_frames().values()
            )
            print(
                datetime.now(UTC).isoformat(), limiter.total_tokens,
                stats.borrowed_tokens, stats.tasks_waiting, get_engine().pool.checkedout(),
                waiting, sep="\t", file=output, flush=True,
            )
            await asyncio.sleep(2)


async def main():
    limiter = anyio.to_thread.current_default_thread_limiter()
    limiter.total_tokens = int(sys.argv[1])
    sampler = asyncio.create_task(sample(limiter))
    config = uvicorn.Config(create_app(), host="0.0.0.0", port=int(sys.argv[2]))
    await uvicorn.Server(config).serve()
    sampler.cancel()


if __name__ == "__main__":
    asyncio.run(main())
