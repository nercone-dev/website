import os
import subprocess
from enum import Enum
from typing import Optional
from pathlib import Path
from fwid import FWID

class StartupMode(Enum):
    PRODUCTION = "Production"
    DEVELOPMENT = "Development"

class Startup:
    # The commit the working directory is checked out at, or "unknown".
    # safe.directory is given on the command line because the repository is
    # owned by another user than the server in the container (root), and git
    # refuses such a repository ("dubious ownership") without it.
    @staticmethod
    def git_version() -> str:
        git = Path("/usr/bin/git")
        if not git.exists():
            return "unknown"

        base = Path.cwd()
        try:
            result = subprocess.run([str(git), "-c", f"safe.directory={base}", "rev-parse", "--short", "HEAD"], text=True, capture_output=True, cwd=base, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return "unknown"

        version = result.stdout.strip()
        if result.returncode != 0 or not version:
            return "unknown"
        return version

    id: FWID = FWID()
    mode: StartupMode = StartupMode.DEVELOPMENT if os.environ.get("WEBSITE_DEV") == "1" else StartupMode.PRODUCTION
    version: str = os.environ.get("WEBSITE_VERSION") or git_version()

class Directories:
    base = Path.cwd()

    public = base.joinpath("public")
    public_data = public.joinpath("data")
    static = public.joinpath("static")
    templates = public.joinpath("templates")

    assets = static.joinpath("assets")

    private = base.joinpath("private")
    logs = private.joinpath("logs")
    databases = private.joinpath("databases")

class Files:
    mime_types = Directories.databases.joinpath("mime.types")
    access_counter = Directories.public_data.joinpath("access_counter.txt")

    class Bundles:
        css_entry  = Directories.assets.joinpath("styles", "index.css")
        css_output = Directories.assets.joinpath("style.css")
        js_entry   = Directories.assets.joinpath("scripts", "index.js")
        js_output  = Directories.assets.joinpath("script.js")
        themes     = sorted(Directories.assets.joinpath("styles", "themes").glob("*.css"))

    class Fonts:
        ttf   = list(Directories.assets.joinpath("fonts").glob("*/*.ttf"))
        woff2 = list(Directories.assets.joinpath("fonts").glob("*/*.woff2"))
        all   = ttf + woff2

    class Logs:
        main = Directories.logs.joinpath("main.log")
        access = Directories.logs.joinpath("access.log")
        error = Directories.logs.joinpath("error.log")
        report = Directories.logs.joinpath("report.log")

class Hostnames:
    local = ["localhost", "127.0.0.1"]
    surface = ["nerc1.dev", "nercone.dev", "d-g-c.net", "diamondgotcat.net", "umineco.dev"]
    onion = ["ltrywxxoxsz25t7voax2i3nyihhkwerxyyxq7qrpteagtdyqdybetuqd.onion"]
    public = surface + onion
    all = local + public

    @classmethod
    def matches(cls, hostname: str) -> bool:
        return any(hostname == candidate or hostname.endswith("." + candidate) for candidate in cls.all)

    @classmethod
    def matches_onion(cls, hostname: str) -> bool:
        return any(hostname == candidate or hostname.endswith("." + candidate) for candidate in cls.onion)

class Ports:
    tcp_host: str = os.environ.get("WEBSITE_TCP_HOST", "0.0.0.0")
    tcp_port: int = int(os.environ.get("WEBSITE_TCP_PORT", "8080"))
    uds: Optional[str] = os.environ.get("WEBSITE_UDS")

class Proxies:
    # The peers whose X-Forwarded-For and X-Forwarded-Proto are believed, as
    # uvicorn read them: addresses or networks separated by commas, "unix" for
    # a peer on the Unix domain socket, "*" for every peer.
    forwarded_allow_ips: str = os.environ.get("FORWARDED_ALLOW_IPS", "127.0.0.1")
