import io
import sys
import zipfile
from pathlib import Path

BUNDLE_NAME = "tailored.mcpb"
EXTENSION_FILES = ("manifest.json", "icon.png")
ROOT_FILES = ("pyproject.toml", "README.md")
SKIPPED_PARTS = {"__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache"}


def source_root() -> Path | None:
    root = Path(__file__).resolve().parents[2]
    return root if (root / "extension" / "manifest.json").is_file() else None


def bundle_files(root: Path) -> list[tuple[Path, str]]:
    files = [(root / "extension" / name, name) for name in EXTENSION_FILES]
    files += [(root / name, name) for name in ROOT_FILES]
    for path in sorted((root / "src" / "tailored").rglob("*")):
        relative = path.relative_to(root)
        if path.is_file() and not SKIPPED_PARTS & set(relative.parts) and path.suffix != ".pyc":
            files.append((path, relative.as_posix()))
    return files


def build_bundle(root: Path) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path, name in bundle_files(root):
            bundle.write(path, name)
    return buffer.getvalue()


def main() -> None:
    root = source_root()
    if root is None:
        raise SystemExit("Não encontrei extension/manifest.json")
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist" / BUNDLE_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(build_bundle(root))
    print(target)


if __name__ == "__main__":
    main()
