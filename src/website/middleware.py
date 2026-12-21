import traceback
from urllib.parse import unquote

from fwid import FWID

from akikaze import Handler, Request
from soyokaze import Method, PlainTextResponse, Response

from typing import Optional

from .logger import log_access, log_error
from .helpers import URL, CommaHeader, CacheControl, ContentSecurityPolicy, PermissionsPolicy, ServerTiming, Minifier, Compressor, compute_xxhash3
from .renderer import render_error_page
from .constants import Startup, StartupMode, Hostnames, Ports

class Middleware:
    # Responses that stand for part of a representation, or for none of it:
    # their body is not the resource, so it is neither rewritten nor hashed.
    partial_statuses = (206, 304, 416)

    async def __call__(self, request: Request, call_next: Handler) -> Response:
        try:
            return await self.handle(request, call_next)

        except Exception:
            try:

                try:
                    id = request.scope["nercone"]["request"]["id"] if "nercone" in request.scope else FWID()
                    log_error(id, traceback.format_exc())
                except Exception:
                    pass

                return await self.send(await render_error_page(request, status_code=500), request)

            except Exception:
                return PlainTextResponse("Internal Server Error", status_code=500)

    async def handle(self, request: Request, call_next: Handler) -> Response:
        request_headers = {key: value.decode("latin-1") for key, value in request.headers.iter_bytes()}
        scheme = request.remote().proto or ("https" if request.security.secure else "http")
        url = URL.from_target(request.target, scheme, request_headers.get("host", ""))

        request.scope.update({"nercone": {
            "logged": False,
            "request": {
                "id": FWID(),
                "url": url,
                "headers": request_headers,
            },
            "response": {
                "compression": True,
                "headers": {
                    "cache-control": CacheControl(),
                    "content-security-policy": ContentSecurityPolicy(),
                    "permissions-policy": PermissionsPolicy(),
                    "server-timing": ServerTiming(),
                },
            },
        }})

        state = request.scope["nercone"]
        timings: ServerTiming = state["response"]["headers"]["server-timing"]
        timings.start("total", "Total")

        if Startup.mode == StartupMode.DEVELOPMENT:
            for key in ("script-src", "style-src", "font-src", "img-src"):
                state["response"]["headers"]["content-security-policy"].append(key, f"localhost:{Ports.tcp_port}")

        host = state["request"]["headers"].get("host", "")
        hostname = host.split(":")[0].strip()
        subdomain = next((hostname[:-(len(candidate) + 1)] for candidate in Hostnames.all if hostname.endswith("." + candidate)), "")

        if Startup.mode == StartupMode.DEVELOPMENT and not Hostnames.matches(hostname):
            return await self.send(PlainTextResponse("許可されていないホスト名でのアクセスです。", status_code=403), request)

        if len(unquote(url.path)) + len(url.query) > 256:
            return await self.send(await render_error_page(request, status_code=414), request)

        if request.method == Method.OPTIONS:
            return await self.send(Response(204), request)

        # Read once and kept, so a retry below hands the route the same body.
        timings.start("receive", "Read body")
        await request.bytes()
        timings.stop("receive")

        original_path = url.path or "/"

        if subdomain in ["", "www"]:
            response = await self.get_response(request, call_next, original_path, "app", "App Total")
            return await self.send(response, request)

        subdomain_path = f"/{'/'.join(subdomain.split('.')[::-1])}{original_path}"

        response = await self.get_response(request, call_next, subdomain_path, "app", "App Total")
        if not 400 <= response.status_code < 500:
            return await self.send(response, request)

        response = await self.get_response(request, call_next, original_path, "app-retry", "App Total (Retry)")
        return await self.send(response, request)

    async def get_response(self, request: Request, call_next: Handler, path: str, key: str, description: Optional[str] = None) -> Response:
        if path != "/" and path.endswith("/"):
            path = path.rstrip("/") or "/"

        query = request.scope["nercone"]["request"]["url"].query
        request.target = f"{path}?{query}" if query else path

        timings: ServerTiming = request.scope["nercone"]["response"]["headers"]["server-timing"]
        timings.start(key, description)
        response = await call_next(request)
        timings.stop(key)

        return response

    async def send(self, response: Response, request: Request) -> Response:
        state = request.scope["nercone"]
        timings: ServerTiming = state["response"]["headers"]["server-timing"]

        def set_header(key: str, value: str, override: bool = True, condition: bool = True) -> None:
            if condition and (override or not response.headers.contains(key)):
                response.headers.set(key, value)

        def add_vary(*headers: str, condition: bool = True) -> None:
            if condition:
                vary = CommaHeader(response.headers.get("vary") or "")
                for header in headers:
                    vary.append(header)
                set_header("Vary", vary.build())

        content_type = response.headers.get("content-type") or ""
        whole = response.status_code not in Middleware.partial_statuses

        if whole:
            body = await response.bytes()

            # Minification
            body = Minifier.apply(body, content_type)

            # Development
            if content_type.startswith(("text/html", "text/css", "text/javascript", "application/javascript", "image/svg+xml")) and Startup.mode == StartupMode.DEVELOPMENT:
                netloc = state["request"]["headers"].get("host", "") or f"localhost:{Ports.tcp_port}"
                origin = f"{state['request']['url'].scheme}://{netloc}"
                body = body.replace(b"https://api.nercone.dev/",    f"{origin}/api/".encode())
                body = body.replace(b"https://assets.nercone.dev/", f"{origin}/assets/".encode())

            # Onion
            host = state["request"]["headers"].get("host", "")
            hostname = host.split(":")[0].strip()

            if content_type.startswith(("text/html", "text/css", "text/javascript", "application/javascript", "image/svg+xml")) and Hostnames.matches_onion(hostname):
                netloc = state["request"]["headers"].get("host", "") or "ltrywxxoxsz25t7voax2i3nyihhkwerxyyxq7qrpteagtdyqdybetuqd.onion"
                origin = f"{state['request']['url'].scheme}://{netloc}"
                body = body.replace(b"https://api.nercone.dev/",    f"{origin}/api/".encode())
                body = body.replace(b"https://assets.nercone.dev/", f"{origin}/assets/".encode())
                request.scope["nercone"]["response"]["headers"]["content-security-policy"].append("img-src", netloc)
                request.scope["nercone"]["response"]["headers"]["content-security-policy"].append("font-src", netloc)
                request.scope["nercone"]["response"]["headers"]["content-security-policy"].append("style-src", netloc)
                request.scope["nercone"]["response"]["headers"]["content-security-policy"].append("script-src", netloc)

            # Compression
            if state["response"]["compression"] and not response.headers.contains("content-encoding") and Compressor.compressible(content_type, len(body)):
                encoding = Compressor.negotiate(state["request"]["headers"].get("accept-encoding"))
                if encoding is not None:
                    timings.start("compress", f"Compress ({encoding})")
                    body = Compressor.compress(body, encoding)
                    timings.stop("compress")

                    set_header("Content-Encoding", encoding)

            response.body = body

        # Information
        set_header("Link", "<https://nercone.dev/sitemap.xml>; rel=\"sitemap\", <https://nercone.dev/robots.txt>; rel=\"robots\"")

        # Proxy
        set_header("X-Content-Type-Options", "nosniff")

        # Cache
        if Startup.mode == StartupMode.DEVELOPMENT:
            set_header("Cache-Control", "no-store")
        elif not state["response"]["headers"]["cache-control"].initial:
            set_header("Cache-Control", state["response"]["headers"]["cache-control"].header)
        elif content_type.startswith(("font/", "audio/")):
            set_header("Cache-Control", "max-age=604800")
        elif content_type.startswith(("text/css", "text/javascript", "application/javascript")):
            set_header("Cache-Control", "max-age=43200")
        else:
            set_header("Cache-Control", "no-cache")

        # Report
        set_header("Reporting-Endpoints", "default=\"https://nercone.dev/report/\", csp-endpoint=\"https://nercone.dev/report/csp/\"")

        # Security
        set_header("Referrer-Policy", "strict-origin-when-cross-origin")
        set_header("Permissions-Policy", state["response"]["headers"]["permissions-policy"].header)
        set_header("Content-Security-Policy", state["response"]["headers"]["content-security-policy"].header)

        set_header("X-Frame-Options", "SAMEORIGIN")

        # Security: Cross-Origin
        origin = state["request"]["headers"].get("origin", "").strip()
        origin_hostname = origin.removeprefix("https://").removeprefix("http://").split("/")[0].split(":")[0]

        add_vary("Origin", "Accept-Encoding")

        if "text/html" in content_type:
            set_header("Cross-Origin-Opener-Policy", "same-origin", override=False)

        if content_type.startswith(("text/css", "text/javascript", "application/javascript", "font/", "image/", "audio/")):
            set_header("Cross-Origin-Resource-Policy", "cross-origin", override=False)

            set_header("Access-Control-Allow-Origin", "*", override=False)
            set_header("Access-Control-Allow-Headers", "*", override=False)

        else:
            set_header("Cross-Origin-Resource-Policy", "same-origin", override=False)

            if Hostnames.matches(origin_hostname):
                add_vary("Origin")

                set_header("Access-Control-Allow-Origin", origin, override=False)
                set_header("Access-Control-Allow-Credentials", "true", override=False)

                if request.method == Method.OPTIONS:
                    set_header("Access-Control-Allow-Methods", "GET, POST, HEAD, OPTIONS", override=False)
                    set_header("Access-Control-Allow-Headers", state["request"]["headers"].get("access-control-request-headers") or "Content-Type, Authorization, X-Requested-With", override=False)
                    set_header("Access-Control-Max-Age", "86400", override=False)

        # ETag / 304 Not Modified
        # A response that already has an ETag (a static file served with byte
        # ranges) answered its conditional request itself.
        if whole and not response.headers.contains("etag"):
            timings.start("etag", "ETag (xxHash3)")
            etag = compute_xxhash3(await response.bytes())
            timings.stop("etag")

            etag_matches = state["request"]["headers"].get("if-none-match", "") == etag
            if etag_matches:
                not_modified = Response(304)
                for key, value in response.headers.iter_bytes():
                    if key not in ("content-length", "content-type", "content-encoding"):
                        not_modified.headers.append(key, value)
                response = not_modified

            set_header("ETag", etag)

        # Debug
        set_header("X-Request-Id", state["request"]["id"].text())

        timings.stop("total")
        set_header("Server-Timing", timings.header)

        if not state["logged"]:
            log_access(request, response)
            state["logged"] = True

        return response
