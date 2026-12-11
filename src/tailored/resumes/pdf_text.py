import io

import pdfplumber

from tailored.errors import InvalidRequestError

MAX_PDF_BYTES = 5 * 1024 * 1024


def extract_text(data: bytes) -> str:
    if not data:
        raise InvalidRequestError("O arquivo enviado está vazio")
    if len(data) > MAX_PDF_BYTES:
        raise InvalidRequestError("O PDF pode ter no máximo 5 MB")
    if not data.startswith(b"%PDF"):
        raise InvalidRequestError("Envie o currículo em PDF")
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
    except Exception as error:
        raise InvalidRequestError("Não foi possível abrir este PDF") from error

    text = "\n".join(page.strip() for page in pages if page.strip())
    if not text:
        raise InvalidRequestError("Este PDF não tem texto selecionável. Ele parece ser uma imagem escaneada")
    return text
