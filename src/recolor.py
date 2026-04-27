"""HSV-based red region detection and color replacement."""

from __future__ import annotations

import cv2
import numpy as np

# OpenCV HSV hue range is 0–179. Red wraps around the boundary,
# so we mask two slices and OR them together.
RED_HUE_RANGES: tuple[tuple[int, int], ...] = ((0, 10), (170, 179))
DEFAULT_SAT_MIN = 70
DEFAULT_VAL_MIN = 50


def hex_to_bgr(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}. Expected #RRGGBB.")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (b, g, r)


def hex_to_hsv(hex_color: str) -> tuple[int, int, int]:
    """Return OpenCV HSV (H:0–179, S/V:0–255) for a hex color."""
    bgr = np.uint8([[list(hex_to_bgr(hex_color))]])
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[0, 0]
    return int(hsv[0]), int(hsv[1]), int(hsv[2])


def build_red_mask(
    hsv_frame: np.ndarray,
    sat_min: int = DEFAULT_SAT_MIN,
    val_min: int = DEFAULT_VAL_MIN,
) -> np.ndarray:
    masks = []
    for low_h, high_h in RED_HUE_RANGES:
        lower = np.array([low_h, sat_min, val_min], dtype=np.uint8)
        upper = np.array([high_h, 255, 255], dtype=np.uint8)
        masks.append(cv2.inRange(hsv_frame, lower, upper))
    mask = masks[0]
    for m in masks[1:]:
        mask = cv2.bitwise_or(mask, m)
    return cv2.medianBlur(mask, 3)


def recolor_frame(
    frame_bgr: np.ndarray,
    target_hex: str,
    sat_min: int = DEFAULT_SAT_MIN,
    val_min: int = DEFAULT_VAL_MIN,
) -> np.ndarray:
    """Replace red regions with the target hex color, preserving original shading."""
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    mask = build_red_mask(hsv, sat_min, val_min)

    target_h, target_s, _ = hex_to_hsv(target_hex)
    bool_mask = mask > 0

    # Replace hue with target hue. Lift saturation toward target so muted reds
    # don't end up as washed-out target color, but keep value to preserve lighting.
    hsv[..., 0] = np.where(bool_mask, target_h, hsv[..., 0])
    blended_s = np.maximum(hsv[..., 1], target_s).astype(np.uint8)
    hsv[..., 1] = np.where(bool_mask, blended_s, hsv[..., 1])

    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
