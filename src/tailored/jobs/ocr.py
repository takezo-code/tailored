import io
import logging
import re
from functools import lru_cache
from typing import Any

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from tailored.errors import InvalidRequestError

MAX_IMAGE_BYTES = 8 * 1024 * 1024
MIN_WIDTH = 1600


@lru_cache
def engine() -> Any:
    logging.getLogger("RapidOCR").setLevel(logging.WARNING)
    from rapidocr import RapidOCR

    return RapidOCR()


def image_to_text(data: bytes) -> str:
    if not data:
        raise InvalidRequestError("O arquivo enviado está vazio")
    if len(data) > MAX_IMAGE_BYTES:
        raise InvalidRequestError("A imagem pode ter no máximo 8 MB")
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError) as error:
        raise InvalidRequestError("Envie uma imagem PNG, JPG ou WEBP") from error

    result = engine()(np.asarray(prepare(image)))
    text = clean("\n".join(result.txts or ()))
    if not text:
        raise InvalidRequestError("Não encontrei texto nesta imagem")
    return text


def prepare(image: Image.Image) -> Image.Image:
    prepared = ImageOps.exif_transpose(image).convert("RGB")
    if prepared.width < MIN_WIDTH:
        scale = MIN_WIDTH / prepared.width
        prepared = prepared.resize((MIN_WIDTH, round(prepared.height * scale)), Image.Resampling.LANCZOS)
    return prepared


def clean(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
