"""Reading uploaded images and label masks."""
import io

import cv2
import numpy as np
from PIL import Image, ImageOps


def load_image(uploaded) -> np.ndarray:
    """Uploaded photo or ultrasound -> RGB uint8 array (phone rotation fixed)."""
    img = Image.open(io.BytesIO(uploaded.getvalue()))
    img = ImageOps.exif_transpose(img).convert("RGB")
    return np.array(img)


def load_mask(uploaded) -> np.ndarray:
    """Uploaded label mask (PNG/JPG/NPY) -> 2-D uint8 array of label values.

    Masks saved as 0/255, or with three grey levels, are turned into
    0/1 or 0/1/2 so they match the label numbers in config.MODELS.
    """
    name = getattr(uploaded, "name", "").lower()
    if name.endswith(".npy"):
        arr = np.load(io.BytesIO(uploaded.getvalue()))
    else:
        arr = np.array(Image.open(io.BytesIO(uploaded.getvalue())))
    if arr.ndim == 3:
        arr = arr[..., :3].max(axis=-1)
    arr = arr.astype(np.int64)
    values = np.unique(arr)
    if set(values.tolist()) <= {0, 1, 2}:
        return arr.astype(np.uint8)
    # Map the sorted grey levels to 0, 1, 2, ...
    mapped = np.searchsorted(values, arr)
    return mapped.astype(np.uint8)


def fill_outline(mask: np.ndarray) -> np.ndarray:
    """HC18 annotations are drawn outlines: fill them so the head is solid."""
    m = (mask > 0).astype(np.uint8)
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(m)
    cv2.drawContours(filled, contours, -1, 1, thickness=cv2.FILLED)
    return filled


def to_gray(img: np.ndarray) -> np.ndarray:
    return img if img.ndim == 2 else cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2GRAY)
