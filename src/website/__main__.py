import sys
from typing import List

from akikaze.cli import CLI

from .logger import log_main
from .helpers import MimeTypes
from .constants import Startup, StartupMode, Ports, Proxies

def arguments() -> List[str]:
    host = f"[{Ports.tcp_host}]" if ":" in Ports.tcp_host else Ports.tcp_host
    argv = [
        "website.app:app",
        "--bind", f"tcp://{host}:{Ports.tcp_port}",
        "--forwarded-allow-ips", Proxies.forwarded_allow_ips,
        # nginx answers as itself; the application does not name its server.
        "--no-server-header",
    ]

    if Ports.uds:
        # nginx runs as another user, so the socket is open to every user;
        # what may reach it is decided by the volume it lives in.
        argv += ["--bind", f"unix:{Ports.uds}", "--uds-mode", "666"]

    if Startup.mode == StartupMode.DEVELOPMENT:
        argv += ["--reload"]
    else:
        argv += ["--workers", "4"]

    return argv

def main() -> None:
    MimeTypes.fetch()

    log_main(f"[STARTED] ID={Startup.id.readable_text} MODE={Startup.mode.value} VERSION={Startup.version}")

    sys.exit(CLI.main(arguments()))

if __name__ == "__main__":
    main()
