import httpx
import mimetypes
from pathlib import Path
from datetime import datetime, timedelta

from ..constants import Files

class MimeTypes:
    url = "https://raw.githubusercontent.com/apache/httpd/trunk/docs/conf/mime.types"
    max_age = timedelta(days=30)

    @staticmethod
    def fetch() -> None:
        if Files.mime_types.exists():
            age = datetime.now() - datetime.fromtimestamp(Files.mime_types.stat().st_mtime)
            if age < MimeTypes.max_age:
                return
        try:
            with httpx.Client(http2=True, timeout=30) as client:
                response = client.get(MimeTypes.url)
                response.raise_for_status()
            Files.mime_types.write_text(response.text, encoding="utf-8")
        except Exception:
            print("Failed to fetch mime.types")

    @staticmethod
    def load() -> None:
        if not Files.mime_types.exists():
            return
        extra = mimetypes.read_mime_types(str(Files.mime_types))
        if extra:
            for ext, mime in extra.items():
                mimetypes.add_type(mime, ext)

    @staticmethod
    def content_type(path: Path) -> str:
        media_type = mimetypes.guess_type(path.name)[0] or "text/plain"
        if media_type.startswith("text/"):
            media_type += "; charset=utf-8"
        return media_type
