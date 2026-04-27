<div align="center">

# Video Color Converter

**운동 영상의 빨간 타겟 부위를 팀 시그니처 색으로 한 번에 변환합니다.**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/managed%20by-uv-FFD43B?logo=python&logoColor=black)](https://docs.astral.sh/uv/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.13-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](#license)

<br />

<img src="assets/before_after.png" alt="Before / After" width="100%" />

<sub>왼쪽: 원본 (빨강 타겟) · 오른쪽: <code>#D4FF5C</code> 시그니처 색으로 변환</sub>

<br /><br />

<img src="assets/screenshot.png" alt="App Screenshot" width="100%" />

<sub>실제 앱 화면 — 사이드바에서 hex 입력 / 컬러 피커 토글, 우측에서 미리보기 비교</sub>

</div>

---

## 무엇을 하나요

운동 가이드 영상에는 자극되는 근육 부위가 보통 **빨간색**으로 칠해져 있습니다. 이 도구는 그 빨간 영역만 골라내어 **팀 / 브랜드 시그니처 색**으로 자연스럽게 교체합니다. 명도와 음영은 그대로 유지되기 때문에 "단색을 덮어씌운" 느낌 없이 부드럽게 바뀝니다.

핵심 아이디어는 단순합니다 — **HSV 색공간**에서 빨강(Hue 0–10, 170–179)을 마스킹하고, 마스크 영역의 Hue/Saturation만 타깃 색으로 옮긴 뒤 Value(밝기)는 보존합니다.

## 한눈에 보는 기능

- **HSV 마스킹** — Hue 양 끝(0°/360°)에 걸친 빨강을 모두 잡아냅니다
- **자연스러운 색 교체** — 명도 보존으로 음영·하이라이트 유지
- **브라우저 UI** — Streamlit 기반, 드래그앤드롭 업로드 → 실시간 미리보기 → 다운로드
- **임계값 조절** — 채도/명도 슬라이더로 마스킹 강도 미세 튜닝
- **배치 가능** — 코어 모듈만 호출해 폴더 단위 일괄 변환 가능

## 시작하기

```bash
# 1. 의존성 설치 (Python 3.12 자동 설치, 가상환경 자동 생성)
uv sync

# 2. UI 실행
uv run streamlit run app.py
```

브라우저가 열리면 사이드바에 **시그니처 색 hex**(`#1E88E5` 등)을 입력하고 영상을 업로드하면 됩니다.

> uv가 없다면: `pip install uv` 또는 [공식 설치 가이드](https://docs.astral.sh/uv/getting-started/installation/) 참고

## 사용 흐름

| 단계 | 동작 |
|---|---|
| 1 | 사이드바에 시그니처 hex 입력 (또는 컬러 피커 토글) |
| 2 | 영상 파일(`.mp4` / `.mov` / `.m4v`) 드래그앤드롭 |
| 3 | 좌/우 미리보기로 변환 결과 확인 |
| 4 | 필요 시 채도/명도 임계값 미세조정 |
| 5 | **영상 전체 변환** 버튼 → 진행률 바 → 결과 다운로드 |

## 동작 원리

```
입력 프레임 (BGR)
   │
   ▼  cv2.cvtColor BGR → HSV
HSV 프레임
   │
   ▼  cv2.inRange × 2 (Hue 0–10, 170–179) + medianBlur
빨강 영역 마스크
   │
   ▼  Hue ← 타깃 Hue,   S ← max(원본 S, 타깃 S),   V ← 원본 V
HSV (재착색)
   │
   ▼  cv2.cvtColor HSV → BGR → mp4v writer
출력 프레임
```

- 빨강은 HSV 원형 색상환에서 **0°와 360°를 가로지르기** 때문에 두 구간으로 나눠 마스킹합니다
- 명도(V)를 보존해 **원본의 음영과 입체감**을 그대로 유지합니다
- 채도(S)는 두 값 중 큰 값을 사용해 **칙칙해지는 현상**을 방지합니다

## 프로젝트 구조

```
Video_Color_Converter/
├── app.py                      # Streamlit UI 진입점
├── src/
│   ├── __init__.py
│   ├── recolor.py              # HSV 마스킹 + 색 교체 코어
│   └── video_processor.py      # 프레임 루프 + 진행률 + 미리보기
├── samples/                    # 입력 영상 폴더 (영상 자체는 gitignored)
│   └── README.md
├── output/                     # 변환 결과 (gitignored)
├── assets/                     # 데모 이미지
├── pyproject.toml              # uv / 의존성 매니페스트
└── README.md
```

## 설정값

| 파라미터 | 기본값 | 설명 |
|---|---|---|
| `target_hex` | — | 변환할 시그니처 색상 (`#RRGGBB`) |
| `sat_min` | `70` | 채도 임계값. 낮을수록 옅은 빨강도 마스크에 포함 |
| `val_min` | `50` | 명도 임계값. 너무 어두운 픽셀은 제외 |
| 출력 코덱 | `mp4v` | OpenCV 표준, 대부분의 플레이어 호환 |

## Python API로 직접 사용

```python
from src.video_processor import process_video

info = process_video(
    input_path="samples/덤벨_프레스.mp4",
    output_path="output/result.mp4",
    target_hex="#1E88E5",
    progress_callback=lambda i, t: print(f"{i}/{t}"),
)
print(info)  # {'frame_count': 179, 'fps': 30.0, 'width': 1920, 'height': 1080}
```

폴더 일괄 변환:

```python
from pathlib import Path
from src.video_processor import process_video

TARGET = "#1E88E5"
for src in Path("samples").glob("*.mp4"):
    dst = Path("output") / f"{src.stem}_recolored.mp4"
    process_video(src, dst, TARGET)
```

## 기술 스택

| 영역 | 도구 |
|---|---|
| 런타임 | Python 3.12 |
| 환경 관리 | uv |
| 영상 처리 | OpenCV 4.13, NumPy 2.4 |
| UI | Streamlit 1.56 |

## 로드맵

- [ ] 빨강 외 임의 소스 색상 마스킹 옵션
- [ ] 배경 음악·오디오 트랙 보존(현재 무음 출력)
- [ ] CLI 진입점 (`vcc convert ...`)
- [ ] GIF / WebM 출력 지원
- [ ] 색상 그라데이션·다중 타깃 매핑

## License

MIT — 자유롭게 사용·수정·배포할 수 있습니다.
