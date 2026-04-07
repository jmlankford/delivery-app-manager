"""Local filesystem image storage with Pillow resize."""
import os
import uuid
from pathlib import Path

from app.config import get_settings

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_DIMENSION = 2048


def save_item_image(image_bytes: bytes, item_id: str) -> str:
    """
    Validate, resize, and save an item image to the media volume.
    Returns the public URL of the saved image.
    """
    from PIL import Image
    import io

    settings = get_settings()
    img = Image.open(io.BytesIO(image_bytes))

    if img.format not in ALLOWED_FORMATS:
        raise ValueError(f"Unsupported image format: {img.format}. Use JPEG, PNG, or WebP.")

    # Resize if needed, preserve aspect ratio
    if img.width > MAX_DIMENSION or img.height > MAX_DIMENSION:
        img.thumbnail((MAX_DIMENSION, MAX_DIMENSION), Image.LANCZOS)

    # Convert to JPEG for consistency
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    filename = f"{uuid.uuid4().hex}.jpg"
    item_dir = Path(settings.media_root) / "images" / "items" / item_id
    item_dir.mkdir(parents=True, exist_ok=True)

    save_path = item_dir / filename
    img.save(save_path, "JPEG", quality=85, optimize=True)

    return f"{settings.media_url}/images/items/{item_id}/{filename}"
