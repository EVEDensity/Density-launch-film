"""Decode a storyboard JPEG with an error that identifies the file."""

from PIL import Image


def read_photo(path):
    try:
        with Image.open(path) as source:
            if source.format != "JPEG":
                raise ValueError("expected a JPEG image")
            return source.convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        raise ValueError(f"Invalid storyboard JPEG {path}: {exc}") from exc
