"""Optional trusted server-to-server boundary for a private hosted frontend."""

import secrets
from uuid import uuid4

from starlette.responses import JSONResponse


class TrustedGateway:
    def __init__(self, app, secret: str):
        self.app = app
        self.secret = secret.encode("utf-8")

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = scope["headers"]
        gateway = [value for name, value in headers if name.lower() == b"x-originscope-gateway"]
        credentials = [value for name, value in headers if name.lower() == b"x-originscope-authorization"]
        if len(gateway) != 1 or not secrets.compare_digest(gateway[0], self.secret) or len(credentials) > 1:
            trace = str(uuid4())
            response = JSONResponse(
                status_code=403,
                content={"code": "GATEWAY_REQUIRED", "message": "Open this private service through its application.",
                         "trace_id": trace, "retryable": False},
                headers={"Cache-Control": "no-store", "X-Trace-ID": trace},
            )
            await response(scope, receive, send)
            return
        safe = [(name, value) for name, value in headers if name.lower() not in (
            b"authorization", b"x-originscope-authorization", b"x-originscope-gateway",
        )]
        if credentials:
            safe.append((b"authorization", credentials[0]))
        await self.app({**scope, "headers": safe}, receive, send)
