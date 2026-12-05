import json
from akikaze import Akikaze, Request
from soyokaze import Response

from ..logger import log_report

def add_report_route(app: Akikaze, path: str, report_type: str) -> None:
    async def report_route(request: Request) -> Response:
        content_type = request.headers.get("content-type") or ""

        if "application/reports+json" not in content_type and "application/csp-report" not in content_type:
            return Response(415)

        try:
            data = json.loads(await request.bytes())
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
            return Response(400)

        if not isinstance(data, (dict, list)):
            return Response(400)

        log_report(request, data, report_type)
        return Response(204)

    app.add_route(path, callback=report_route, methods=["POST"])
