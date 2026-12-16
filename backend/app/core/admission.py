"""在 ASGI 入口排隊，不占用同步路由與資料庫工作所需的執行緒。"""

import asyncio

from starlette.types import ASGIApp, Receive, Scope, Send


class AdmissionMiddleware:
    def __init__(self, app: ASGIApp, *, limit: int, prefix: str) -> None:
        self.app = app
        self.slots = asyncio.Semaphore(limit)
        self.prefix = prefix + "/"

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["path"].startswith(self.prefix):
            async with self.slots:
                await self.app(scope, receive, send)
        else:
            await self.app(scope, receive, send)
