---
name: hjk-style
description: Apply the HJK Style (a personal travel-film style) to DaVinci Resolve Studio timelines — cut editing synced to BGM drum hits and color grading with the HJK clip/group node templates (Dehancer-based film look). Use when the user asks to "HJK Style로 컷 편집", "HJK Style로 Color 편집", or to apply/learn/update the HJK Style in DaVinci Resolve.
---

# HJK Style

## 먼저 알릴 것 (매번)
- 이 스타일은 **작성자 개인 스타일을 반복 적용하려고** 만든 것입니다. 일반적인 정답이 아닙니다.
- **DaVinci Resolve Studio(유료)와 Dehancer Pro(유료, OFX)가 필수**입니다. 무료판 Resolve는 외부 스크립팅이 안 됩니다. Dehancer가 없으면 룩이 완성되지 않습니다(`docs/group-node-guide.md` 3장).

## 읽을 문서
1. `docs/style.md` — 규칙 원본. 작업 전에 반드시 읽습니다. "(사용자 정의)" 규칙이 학습 수치보다 우선합니다.
2. `docs/group-node-guide.md` — Group 1 룩 설치(사람이 UI에서 1회), Dehancer 없는 환경 대응
3. `docs/resolve-api-notes.md` — API 함정(그룹 DRX 적용 불가, Out 마크 포함, 홀수 프레임 등)

## 작업 원칙
- 원본을 건드리지 않습니다. 새 로컬 버전(`Claude_vN`), 새 타임라인이나 복제본에서 작업하고, 큰 변경 전에는 타임라인을 복제해 백업합니다.
- 사용자가 직접 바꾼 것(트림, 삭제한 클립, BGM 위치, 꺼 둔 노드)은 되돌리지 않습니다.
- 컬러 작업 전에 클립의 카메라·감마를 확인합니다(`MediaPoolItem.GetClipProperty()`의 Camera, Gamma Notes 등, 또는 사용자에게 질문). Sony S-Log3 / S-Gamut3.Cine가 아니면 Clip의 Input CST(Input Color Space, Input Gamma)를 바꿔야 하며, OFX 값은 API로 못 바꾸므로 사용자에게 UI에서 바꾸도록 안내합니다.
- 그룹 룩(Group 1)이 프로젝트에 없으면 API로 만들 수 없으므로, 사용자에게 `docs/group-node-guide.md` 2장을 안내합니다. `python3 tools/check_group.py "Group 1"`로 확인합니다.
- 결과는 렌더(`Timeline.ExportFrame`)로 측정하고, 콘택트 시트를 보여 준 뒤 확인을 받습니다.
- 규칙과 실제가 맞지 않거나(예: BGM보다 클립이 훨씬 김) 규칙끼리 부딪히면, 고르지 말고 사용자에게 묻습니다.

## 도구
`tools/`의 스크립트는 `python3`(numpy)와 `ffmpeg`를 씁니다. Resolve 연결은 `tools/resolve_conn.py`를 씁니다.
- `beats.py`(BPM), `accents.py`(드럼 히트), `stability.py`(In/Out 추천), `dump_timeline.py`, `measure_look.py`, `check_group.py`
- DRX 템플릿: `looks/HJK_clip_template_base.drx`, `looks/HJK_clip_template_dark.drx`, `looks/HJK_group1_post.drx`
