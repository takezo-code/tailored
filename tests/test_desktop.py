import socket
from types import SimpleNamespace
from typing import Any

import pytest

from tailored import desktop


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port: int = probe.getsockname()[1]
        return port


def test_reports_not_running_when_nothing_listens() -> None:
    assert not desktop.is_running(f"http://127.0.0.1:{free_port()}")


def test_only_opens_the_browser_when_tailored_is_already_running(monkeypatch: pytest.MonkeyPatch) -> None:
    opened: list[str] = []
    monkeypatch.setattr(desktop, "is_running", lambda url: True)
    monkeypatch.setattr(desktop.webbrowser, "open", opened.append)

    def fail(port: int) -> Any:
        raise AssertionError("must not start a second server")

    monkeypatch.setattr(desktop, "build_server", fail)

    desktop.main()

    assert opened == ["http://localhost:8000"]


def test_opens_the_browser_once_the_server_has_started(monkeypatch: pytest.MonkeyPatch) -> None:
    opened: list[str] = []
    monkeypatch.setattr(desktop.webbrowser, "open", opened.append)

    desktop.open_when_ready("http://localhost:8000", SimpleNamespace(started=True))  # type: ignore[arg-type]

    assert opened == ["http://localhost:8000"]


def test_uses_the_source_bundled_in_the_executable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(desktop.sys, "_MEIPASS", "/bundle", raising=False)

    assert desktop.bundled_source_dir() is not None
    assert desktop.bundled_source_dir().as_posix() == "/bundle/tailored-source"  # type: ignore[union-attr]
