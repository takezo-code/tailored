from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

root = Path(SPECPATH).parent
package = root / "src" / "tailored"

datas = [
    (str(package / "static"), "tailored/static"),
    (str(package / "documents" / "fonts"), "tailored/documents/fonts"),
    (str(package / "migrations"), "tailored/migrations"),
    (str(root / "extension"), "tailored-source/extension"),
    (str(package), "tailored-source/src/tailored"),
    (str(root / "pyproject.toml"), "tailored-source"),
    (str(root / "README.md"), "tailored-source"),
]
binaries = []
hiddenimports = collect_submodules("tailored")

for name in ("rapidocr", "onnxruntime", "uvicorn", "alembic", "pdfplumber", "fpdf"):
    package_datas, package_binaries, package_imports = collect_all(name)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_imports

analysis = Analysis(
    [str(root / "packaging" / "launcher.py")],
    pathex=[str(root / "src")],
    datas=datas,
    binaries=binaries,
    hiddenimports=hiddenimports,
    excludes=["tkinter", "pytest", "mypy", "ruff"],
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    exclude_binaries=True,
    name="Tailored",
    console=True,
    upx=False,
)
app = COLLECT(exe, analysis.binaries, analysis.datas, name="Tailored", upx=False)
