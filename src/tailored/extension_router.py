from fastapi import APIRouter, Response

from tailored.errors import NotFoundError
from tailored.extension import BUNDLE_NAME, build_bundle, source_root

router = APIRouter(prefix="/api/extension", tags=["extension"])


@router.get("", response_class=Response)
def download_extension() -> Response:
    root = source_root()
    if root is None:
        raise NotFoundError("O pacote da extensão não está disponível nesta instalação")
    return Response(
        content=build_bundle(root),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{BUNDLE_NAME}"'},
    )
