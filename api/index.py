"""Vercel ASGI entrypoint for Smart MARVI API Dispatcher."""
import os
import sys
from urllib.parse import parse_qs, unquote, urlencode

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from server import app as _inner_app


class VercelRewriteMiddleware:
    """Restore original /api/<route> ASGI path from vercel.json __path__ rewrite param."""

    def __init__(self, inner_app):
        self.inner_app = inner_app

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http":
            qs = parse_qs(scope.get("query_string", b"").decode("utf-8"), keep_blank_values=True)
            if "__path__" in qs:
                raw_sub = unquote(qs.pop("__path__")[0]).lstrip("/")
                clean_qs = urlencode([(k, v) for k, vals in qs.items() for v in vals]).encode("utf-8")
                scope = dict(scope)
                scope["path"] = f"/api/{raw_sub}" if raw_sub else "/api/"
                scope["query_string"] = clean_qs
        await self.inner_app(scope, receive, send)


app = VercelRewriteMiddleware(_inner_app)
