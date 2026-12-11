"""Export the SmartShift site for Cloudflare Workers Static Assets or Pages."""

import asyncio
import json
from pathlib import Path
from shutil import copytree, rmtree
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from fastapi import Request, Response
from starlette.exceptions import HTTPException

from app.config import INDEX_SITE, ROOT, SERVICES, SITE_URL, active
from app.main import handle_http, health, secure
from app.routers import pages, seo, services


def export_request(path):
    origin = urlsplit(SITE_URL or "http://localhost")
    request = Request(
        {"type": "http", "method": "GET", "path": path, "root_path": "",
         "scheme": origin.scheme, "headers": [(b"host", origin.netloc.encode("ascii"))],
         "query_string": b""}
    )
    request.state.static_site = True
    return request


def write_headers(directory):
    response = secure(Response(), "", form_action="'none'")
    header_lines = [
        f"  {key}: {value}"
        for key, value in response.headers.items()
        if key != "content-length"
    ]
    if not INDEX_SITE:
        header_lines.append("  X-Robots-Tag: noindex, nofollow")
    header_lines.extend(["", "/health", "  Content-Type: application/json; charset=utf-8"])
    (directory / "_headers").write_text("/*\n" + "\n".join(header_lines) + "\n", encoding="utf-8")


def build(destination=ROOT.parent / "dist"):
    with TemporaryDirectory(dir=destination.parent, prefix=".cloudflare-build-") as temporary:
        output = Path(temporary) / "dist"
        copytree(ROOT / "static", output / "static")

        routes = {"/": pages.home, "/services": services.overview}
        routes.update((path, pages.show_page) for path in pages.PAGES)
        for path, handler in routes.items():
            filename = "index.html" if path == "/" else path.strip("/") + ".html"
            (output / filename).write_bytes(handler(export_request(path)).body)

        service_directory = output / "services"
        service_directory.mkdir()
        for service in active(SERVICES):
            slug = service["slug"]
            response = services.detail(export_request(f"/services/{slug}"), slug)
            (service_directory / f"{slug}.html").write_bytes(response.body)

        not_found = asyncio.run(handle_http(export_request("/404"), HTTPException(404)))
        (output / "404.html").write_bytes(not_found.body)
        (output / "robots.txt").write_text(seo.robots(), encoding="utf-8")
        (output / "sitemap.xml").write_bytes(seo.sitemap().body)
        (output / "health").write_text(json.dumps(health()), encoding="utf-8")
        write_headers(output)

        if destination.exists():
            rmtree(destination)
        output.rename(destination)
    print(f"Cloudflare build ready at {destination}")


if __name__ == "__main__":
    build()
