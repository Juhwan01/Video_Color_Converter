"""Streamlit UI for Video Color Converter."""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

import streamlit as st

from src.video_processor import extract_preview_frame, process_video

HEX_RE = re.compile(r"^#?([0-9A-Fa-f]{6})$")
ROOT = Path(__file__).parent
OUTPUT_DIR = ROOT / "output"


def normalize_hex(value: str) -> str | None:
    match = HEX_RE.match(value.strip())
    if not match:
        return None
    return "#" + match.group(1).upper()


st.set_page_config(
    page_title="Video Color Converter",
    page_icon="🎨",
    layout="wide",
)

st.title("Video Color Converter")
st.caption("운동 영상의 빨간 타겟 부위를 팀 시그니처 색으로 한 번에 변환합니다.")

with st.sidebar:
    st.header("색상 설정")

    color_input = st.text_input(
        "시그니처 색상 (Hex)",
        value="",
        placeholder="#1E88E5",
        help="비워두면 컬러 피커 값을 사용합니다.",
    )

    use_picker = st.toggle("컬러 피커 사용", value=False)
    picker_value = st.color_picker("색 선택", "#1E88E5") if use_picker else None

    target_hex: str | None = None
    if color_input.strip():
        target_hex = normalize_hex(color_input)
        if target_hex is None:
            st.warning("Hex 형식이 올바르지 않습니다. 예: `#1E88E5`")
    elif picker_value:
        target_hex = picker_value.upper()

    if target_hex:
        st.markdown(
            f"<div style='padding:8px;border-radius:8px;background:{target_hex};"
            f"color:white;text-align:center;font-weight:600;'>"
            f"{target_hex}</div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.subheader("고급 옵션")
    sat_min = st.slider(
        "채도 임계값 (S min)",
        0, 255, 70,
        help="값이 낮을수록 더 많은 픽셀을 빨간색으로 인식합니다.",
    )
    val_min = st.slider(
        "명도 임계값 (V min)",
        0, 255, 50,
        help="값이 높을수록 어두운 빨강을 제외합니다.",
    )

uploaded = st.file_uploader(
    "영상 업로드",
    type=["mp4", "mov", "m4v"],
    help="MP4, MOV, M4V 형식을 지원합니다.",
)

if uploaded is None:
    st.info("좌측 사이드바에서 시그니처 색상을 설정하고, 변환할 영상을 업로드하세요.")
    st.stop()

with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded.name).suffix) as tmp:
    tmp.write(uploaded.read())
    input_path = Path(tmp.name)

st.subheader("미리보기")
try:
    original, recolored = extract_preview_frame(
        input_path,
        target_hex,
        sat_min=sat_min,
        val_min=val_min,
    )
    col1, col2 = st.columns(2)
    with col1:
        st.image(original, caption="원본", use_container_width=True)
    with col2:
        if recolored is not None:
            st.image(recolored, caption=f"변환 미리보기 · {target_hex}", use_container_width=True)
        else:
            st.info("색상을 입력하면 변환 결과 미리보기가 표시됩니다.")
except Exception as exc:
    st.error(f"미리보기를 만들 수 없습니다: {exc}")

st.divider()

if not target_hex:
    st.warning("색상을 입력하면 변환 버튼이 활성화됩니다.")
    st.stop()

if st.button("영상 전체 변환", type="primary", use_container_width=True):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{Path(uploaded.name).stem}_recolored{Path(uploaded.name).suffix}"

    progress = st.progress(0.0, text="변환을 시작합니다…")

    def on_progress(idx: int, total: int) -> None:
        if total > 0:
            ratio = min(idx / total, 1.0)
            progress.progress(ratio, text=f"프레임 {idx} / {total}")

    try:
        info = process_video(
            input_path,
            output_path,
            target_hex,
            sat_min=sat_min,
            val_min=val_min,
            progress_callback=on_progress,
        )
        progress.progress(1.0, text="변환 완료")
        st.success(
            f"총 {info['frame_count']}프레임 · {info['fps']:.1f}fps · "
            f"{info['width']}×{info['height']} 변환 완료"
        )
        with open(output_path, "rb") as f:
            st.download_button(
                "결과 영상 다운로드",
                data=f.read(),
                file_name=output_path.name,
                mime="video/mp4",
                use_container_width=True,
            )
    except Exception as exc:
        st.error(f"변환 실패: {exc}")
