"""Remote-hosting entrypoint: run the BOE MCP server over streamable HTTP.

Reuses the existing FastMCP server unchanged and only swaps stdio for the
streamable-http transport so it can be exposed as a remote connector.
The MCP endpoint is served at /mcp.

Runs the app directly with uvicorn (instead of mcp.run()) so we can add
CORS support for browser-based clients (e.g. claude.ai) and trust Fly's
X-Forwarded-Proto header -- without it, uvicorn builds redirects (for the
/mcp -> /mcp/ trailing-slash normalization) as http:// even when the
original request was https://, which browsers refuse to follow.
"""

import os

import uvicorn
from starlette.middleware.cors import CORSMiddleware

from boe_mcp.server import mcp


def main() -> None:
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))

    app = CORSMiddleware(
        mcp.streamable_http_app(),
        allow_origins=["*"],
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["mcp-session-id"],
    )

    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
    uvicorn.Server(config).run()


if __name__ == "__main__":
    main()
