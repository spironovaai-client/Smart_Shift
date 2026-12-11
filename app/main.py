import secrets

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from starlette.middleware.gzip import GZipMiddleware

from .config import HTTPS_ONLY, ROOT
from .dependencies import render
from .routers import enquiries, pages, seo, services

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1024, compresslevel=4)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
for router in (pages.router, services.router, enquiries.router, seo.router):
    app.include_router(router)


def secure(response, nonce, *, form_action="'self'"):
    scripts = f"'self' 'nonce-{nonce}'" if nonce else "'self'"
    response.headers["Content-Security-Policy"] = (
        f"default-src 'self'; script-src {scripts}; style-src 'self'; "
        "img-src 'self' data:; font-src 'self'; object-src 'none'; base-uri 'none'; "
        f"frame-ancestors 'none'; frame-src https://www.google.com; form-action {form_action}"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if HTTPS_ONLY:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.middleware("http")
async def protect(request: Request, call_next):
    request.state.nonce = secrets.token_urlsafe(24)
    response = await call_next(request)
    if request.url.path.startswith("/static/") and response.status_code in {200, 304}:
        if request.url.path.endswith(".css") and not request.query_params.get("v"):
            response.headers["Cache-Control"] = "no-cache"
        else:
            response.headers["Cache-Control"] = "public, max-age=86400, stale-while-revalidate=604800"
    return secure(response, request.state.nonce)


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}


@app.exception_handler(HTTPException)
async def handle_http(request, error):
    if error.status_code == 404 and not request.url.path.startswith("/static/"):
        return render(request, "errors/404.html", "Page Not Found | SmartShift", "Find your way back to SmartShift Packers and Movers.", status=404)
    return PlainTextResponse(str(error.detail), status_code=error.status_code, headers=error.headers)


@app.exception_handler(500)
async def handle_server_error(request, error):
    response = render(request, "errors/500.html", "Something Went Wrong | SmartShift", "Return to the SmartShift home page or contact us by phone.", status=500, private=True)
    return secure(response, getattr(request.state, "nonce", ""))
