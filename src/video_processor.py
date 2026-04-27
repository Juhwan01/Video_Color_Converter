"""Video-level processing: frame iteration, encoding, progress reporting."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from .recolor import DEFAULT_SAT_MIN, DEFAULT_VAL_MIN, recolor_frame

ProgressCallback = Callable[[int, int], None]


def process_video(
    input_path: str | Path,
    output_path: str | Path,
    target_hex: str,
    sat_min: int = DEFAULT_SAT_MIN,
    val_min: int = DEFAULT_VAL_MIN,
    progress_callback: ProgressCallback | None = None,
) -> dict:
    """Recolor every frame of a video and write the result to disk.

    Returns metadata: frame_count, fps, width, height.
    """
    input_path = Path(input_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(f"Cannot open writer for: {output_path}")

    processed = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            recolored = recolor_frame(frame, target_hex, sat_min=sat_min, val_min=val_min)
            writer.write(recolored)
            processed += 1
            if progress_callback:
                progress_callback(processed, total)
    finally:
        cap.release()
        writer.release()

    return {
        "frame_count": processed,
        "fps": fps,
        "width": width,
        "height": height,
    }


def extract_preview_frame(
    input_path: str | Path,
    target_hex: str | None,
    frame_index: int = 0,
    sat_min: int = DEFAULT_SAT_MIN,
    val_min: int = DEFAULT_VAL_MIN,
) -> tuple[np.ndarray, np.ndarray | None]:
    """Grab a single frame and optionally produce its recolored variant (RGB)."""
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {input_path}")
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise RuntimeError(f"Cannot read frame {frame_index} from {input_path}")

    original_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    if target_hex is None:
        return original_rgb, None

    recolored = recolor_frame(frame, target_hex, sat_min=sat_min, val_min=val_min)
    recolored_rgb = cv2.cvtColor(recolored, cv2.COLOR_BGR2RGB)
    return original_rgb, recolored_rgb
