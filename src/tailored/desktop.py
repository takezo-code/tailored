import os
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

import uvicorn

from tailored.config import get_settings

STARTUP_TIMEOUT_SECONDS = 30


def bundled_source_dir() -> Path | None:
    bundle = getattr(sys, "_MEIPASS", None)
    return Path(bundle) / "tailored-source" if bundle else None


def is_running(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url}/api/health", timeout=1) as response:
            return bool(response.status == 200)
    except OSError:
        return False


def open_when_ready(url: str, server: uvicorn.Server) -> None:
    deadline = time.monotonic() + STARTUP_TIMEOUT_SECONDS
    while not server.started and time.monotonic() < deadline:
        time.sleep(0.2)
    if server.started:
        webbrowser.open(url)


def build_server(port: int) -> uvicorn.Server:
    from tailored.main import create_app

    config = uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="warning", access_log=False)
    return uvicorn.Server(config)


def main() -> None:
    source = bundled_source_dir()
    if source and "TAILORED_SOURCE_DIR" not in os.environ:
        os.environ["TAILORED_SOURCE_DIR"] = str(source)
        get_settings.cache_clear()

    url = get_settings().public_url
    if is_running(url):
        print(f"O Tailored já está aberto em {url}")
        webbrowser.open(url)
        return

    from tailored.migrate import upgrade_database

    upgrade_database()
    server = build_server(urlparse(url).port or 8000)
    threading.Thread(target=open_when_ready, args=(url, server), daemon=True).start()
    print(f"Tailored rodando em {url}")
    print("Feche esta janela para encerrar.")
    server.run()


if __name__ == "__main__":
    main()
