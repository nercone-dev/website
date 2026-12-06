import asyncio

from akikaze import Akikaze, HTTPException, Request
from soyokaze import Response, PlainTextResponse, JSONResponse

from .helpers import add_report_route, Counter, MimeTypes, Minifier, CSSBundler, JSBundler, SystemInfo
from .resolver import resolve_static
from .renderer import render_thumbnail_png, render_error_page, default_response, file_response
from .constants import Startup, Directories, Files
from .middleware import Middleware

MimeTypes.load()

app = Akikaze()
app.add_middleware(Middleware())

# Bundles are larger than Minifier.max_filesize, so they are minified when
# built instead of in the middleware.
def minify_css_bundle(content: str) -> str:
    return Minifier.text(content, "text/css")

def minify_js_bundle(content: str) -> str:
    return Minifier.text(content, "text/javascript")

css_bundler = CSSBundler(Files.Bundles.css_entry, Files.Bundles.css_output, Directories.assets, transform=minify_css_bundle)
js_bundler  = JSBundler(Files.Bundles.js_entry, Files.Bundles.js_output, Directories.assets, transform=minify_js_bundle)
theme_bundlers = {path.stem: CSSBundler(path, path, Directories.assets, transform=minify_css_bundle) for path in Files.Bundles.themes}
system_info = SystemInfo()

add_report_route(app, "/report", "DEFAULT")
add_report_route(app, "/report/csp", "CSP")

# Errors the framework raises (405, a path it cannot parse) as the site's own pages
@app.exception_handler(HTTPException)
async def http_exception(request: Request, error: HTTPException) -> Response:
    response = await render_error_page(request, status_code=error.status_code)
    for key, value in (error.headers or {}).items():
        response.headers.set(key, value)
    return response

@app.get("/ping")
async def ping() -> Response:
    return PlainTextResponse("pong!")

# API v1
@app.get("/api/v1/status")
async def status() -> Response:
    return JSONResponse(
        {
            "status": "ok",
            "counter": Counter(Files.access_counter).get(),
            "startup": {
                "id": Startup.id.text(),
                "version": Startup.version,
                "mode": Startup.mode.value,
            },
            "system": await asyncio.to_thread(system_info.snapshot),
        }
    )

# MTA-STS
@app.get("/mta-sts/.well-known/mta-sts.txt")
async def mta_sts(request: Request) -> Response:
    request.scope["nercone"]["response"]["headers"]["cache-control"].set("max-age", "2592000")
    return PlainTextResponse("version: STSv1\r\nmode: enforce\r\nmx: mx.nercone.dev\r\nmax_age: 2592000")

# Access Counter Trigger
@app.get("/assets/images/counter.png")
async def access_counter_trigger(request: Request) -> Response:
    try:
        if file := resolve_static("/assets/images/checker.png", timings=request.scope["nercone"]["response"]["headers"]["server-timing"]):
            Counter(Files.access_counter).increase()
            request.scope["nercone"]["response"]["headers"]["cache-control"].set("no-store")
            return await file_response(file, request=request)

        response = PlainTextResponse("Not Found: checker.png", status_code=404)
        return response

    except PermissionError:
        response = PlainTextResponse("Permission Error: checker.png", status_code=403)
        return response

# Auto-generated Thumbnail
@app.get("/assets/images/templates/thumbnail/generate/{template}")
async def generate_thumbnail(request: Request, template: str) -> Response:
    query_params = {key: values[0] for key, values in request.scope["nercone"]["request"]["url"].params.items()}
    path = query_params.get("path", "/")
    title = query_params.get("title", "Untitled Page")
    description = query_params.get("description", "No description.")

    try:
        png = render_thumbnail_png(path, title, description, template=template, timings=request.scope["nercone"]["response"]["headers"]["server-timing"])
        return Response(200, headers={"content-type": "image/png"}, body=png)
    except FileNotFoundError:
        return await render_error_page(request=request, status_code=404, message="サムネイルの生成に必要なテンプレートが見つかりません。", joke_message="はにゃ？")
    except PermissionError:
        return await render_error_page(request=request, status_code=403, message="ねえ、今サムネイル生成のエンドポイント悪用して攻撃しようとした？したよね？？ディレクトリトラバーサルでしょ？知ってるよ？怒ってないから正直に言って？ね？ね？？", joke_message="嘘つきには針千本プレゼント！このメッセージを読んだ後、100年以内限定！飲用補助サービスが無料でついてきます！今すぐ正直に言え！！")

# Fake Error Page
@app.get("/error/{status_code}")
async def fake_error_page(request: Request, status_code: str) -> Response:
    if status_code.isdecimal():
        response = await render_error_page(request=request, status_code=int(status_code))
        # The page shows any code, but only 200 to 599 can end a request
        # (RFC 9110 §15); a client reads anything else as a 5xx.
        if not 200 <= response.status_code <= 599:
            response.status_code = 500
        return response
    elif status_code == "server":
        return await render_error_page(request=request, status_code=500)
    else:
        return await render_error_page(request=request, status_code=400, message="errorエンドポイントのパスには「server」またはHTTPレスポンスステータスコードのみが使用可能です。", joke_message="HTTP/1.1 600 Not Normal")

# Bundle Styles
@app.get("/assets/style.css")
async def bundle_styles(request: Request) -> Response:
    timings = request.scope["nercone"]["response"]["headers"]["server-timing"]
    timings.start("bundle", "Bundle Styles")
    content = css_bundler.build()
    timings.stop("bundle")
    return Response(200, headers={"content-type": "text/css; charset=utf-8"}, body=content)

# Bundle Theme Style
@app.get("/assets/styles/themes/{file}")
async def bundle_theme(request: Request, file: str) -> Response:
    bundler = theme_bundlers.get(file.removesuffix(".css")) if file.endswith(".css") else None
    if bundler is None:
        return await default_response(f"assets/styles/themes/{file}", request=request)
    timings = request.scope["nercone"]["response"]["headers"]["server-timing"]
    timings.start("bundle", "Bundle Theme")
    content = bundler.build()
    timings.stop("bundle")
    return Response(200, headers={"content-type": "text/css; charset=utf-8"}, body=content)

# Bundle Scripts
@app.get("/assets/script.js")
async def bundle_scripts(request: Request) -> Response:
    timings = request.scope["nercone"]["response"]["headers"]["server-timing"]
    timings.start("bundle", "Bundle Scripts")
    content = js_bundler.build()
    timings.stop("bundle")
    return Response(200, headers={"content-type": "text/javascript; charset=utf-8"}, body=content)

# Default
@app.route("/{path:path}", methods=["GET", "POST", "HEAD"])
async def default_route(request: Request, path: str) -> Response:
    return await default_response(path, request=request)
