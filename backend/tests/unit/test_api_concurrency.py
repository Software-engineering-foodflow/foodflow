"""驗證進入同步資料庫工作之前就會排隊，錯誤回應後仍能釋放名額。"""

import asyncio

import httpx2
from fastapi import APIRouter, HTTPException

from app.core.db import POOL_SIZE
from app.main import create_app
from app.modules.auth.dependencies import get_current_employee


def test_queue_before_auth_and_release_on_error():
    async def exercise():
        router = APIRouter()

        @router.get("/probe")
        def probe():
            return {"ok": True}

        app = create_app(extra_api_routers=[router])
        full = asyncio.Event()
        release = asyncio.Event()
        entered = 0

        async def authenticate():
            nonlocal entered
            entered += 1
            order = entered
            if entered == POOL_SIZE:
                full.set()
            await release.wait()
            if order <= POOL_SIZE:
                raise HTTPException(401)

        app.dependency_overrides[get_current_employee] = authenticate
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app), base_url="http://test"
        ) as client:
            async with asyncio.TaskGroup() as group:
                requests = [
                    group.create_task(client.get("/api/v1/probe")) for _ in range(POOL_SIZE + 1)
                ]
                await full.wait()
                assert entered == POOL_SIZE
                release.set()
            statuses = sorted(task.result().status_code for task in requests)
            assert statuses == [200] + [401] * POOL_SIZE

    asyncio.run(asyncio.wait_for(exercise(), timeout=10))
