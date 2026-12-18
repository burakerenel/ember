"""Gateway: the HTTP layer in front of Ember.

In Docker, Ember's life and language model run in one container (``ember``)
and this small proxy runs in another (``api``). The web interface talks to the
gateway, the gateway passes every ``/api/...`` request on to Ember and streams
the answer back. HTTP request logs stay here, so Ember's own log only shows
what happens to Ember.

    python -m ember api        # EMBER_MODEL_URL=http://ember:8000
"""

import os

MODEL_URL = os.environ.get("EMBER_MODEL_URL", "http://127.0.0.1:8100").rstrip("/")
HOP = {"connection", "keep-alive", "transfer-encoding", "content-length", "content-encoding", "host"}


def create_gateway(model_url: str | None = None, transport=None):
    import httpx
    from fastapi import FastAPI, Request
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse, StreamingResponse

    base = (model_url or MODEL_URL).rstrip("/")
    app = FastAPI(title="Ember gateway")
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
                       allow_methods=["*"], allow_headers=["*"])
    client = httpx.AsyncClient(base_url=base, timeout=httpx.Timeout(None, connect=5.0), transport=transport)

    @app.api_route("/api/{path:path}", methods=["GET", "POST"])
    async def forward(path: str, request: Request):
        headers = {k: v for k, v in request.headers.items() if k.lower() not in HOP}
        req = client.build_request(request.method, f"/api/{path}", params=request.query_params,
                                   headers=headers, content=await request.body())
        try:
            res = await client.send(req, stream=True)
        except httpx.HTTPError:
            return JSONResponse({"error": "Ember'a ulaşılamıyor.", "busy": True}, status_code=503)
        out = {k: v for k, v in res.headers.items() if k.lower() not in HOP}

        async def body():
            try:
                async for chunk in res.aiter_raw():
                    yield chunk
            finally:
                await res.aclose()

        return StreamingResponse(body(), status_code=res.status_code, headers=out,
                                 media_type=res.headers.get("content-type"))

    return app


def serve_gateway(host: str = "0.0.0.0", port: int = 8000) -> None:
    import logging

    import uvicorn

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
    uvicorn.run(create_gateway(), host=host, port=port, log_level="info")
