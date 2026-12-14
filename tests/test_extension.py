import io
import json
import tomllib
import zipfile
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent


def test_downloads_the_claude_desktop_extension(client: TestClient) -> None:
    response = client.get("/api/extension")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert 'filename="tailored.mcpb"' in response.headers["content-disposition"]
    with zipfile.ZipFile(io.BytesIO(response.content)) as bundle:
        names = bundle.namelist()
        manifest = json.loads(bundle.read("manifest.json"))
    assert {"manifest.json", "icon.png", "pyproject.toml", "README.md"} <= set(names)
    assert "src/tailored/mcp_server.py" in names
    assert manifest["icon"] == "icon.png"
    assert "src/tailored/documents/fonts/DejaVuSans.ttf" in names
    assert "src/tailored/migrations/versions/0001_create_base_resume.py" in names
    assert not [name for name in names if "__pycache__" in name or name.endswith(".pyc")]
    assert manifest["server"]["type"] == "uv"


def test_manifest_matches_the_package_version() -> None:
    manifest = json.loads((ROOT / "extension" / "manifest.json").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    assert manifest["version"] == project["version"]
    assert manifest["compatibility"]["runtimes"]["python"] == project["requires-python"]
