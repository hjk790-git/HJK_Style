# HJK Style for DaVinci Resolve Studio

**버전 <!-- version -->2026.11.29.12<!-- /version -->** · [변경 기록](history.md)

> [!WARNING]
> **이 저장소는 작성자(HJK)의 개인 영상 스타일을 반복 적용하려고 만든 것입니다.** 일반적인 정답이나 범용 프리셋이 아닙니다.
>
> **필수 유료 소프트웨어:**
> - **DaVinci Resolve Studio** (유료). 무료판 DaVinci Resolve는 외부 스크립팅 API를 지원하지 않습니다.
> - **Dehancer Pro** (유료 OFX 플러그인). 룩의 핵심 노드라서 없으면 룩이 완성되지 않습니다. 없는 환경에서 노드 구성을 맞추는 방법은 [docs/group-node-guide.md](docs/group-node-guide.md)에 있습니다.

> [!IMPORTANT]
> **컬러는 Sony S-Log3 / S-Gamut3.Cine 촬영본을 기준으로 만들어졌습니다.**
> 다른 카메라나 다른 프로파일로 찍은 클립을 쓰려면, Clip 노드의 **Input CST**에서 **Input Color Space**와 **Input Gamma**를 그 카메라 기종과 촬영 프로파일에 맞게 반드시 바꿔야 합니다.
> (예: Canon C-Log3 → Cinema Gamut / Canon Log 3, Panasonic V-Log → V-Gamut / V-Log, Fujifilm F-Log2 → F-Gamut / F-Log2, Apple Log → Rec.2020 / Apple Log)
> 출력 쪽(Group의 Output CST)은 바꾸지 않습니다. 이 설정이 틀리면 노출과 색이 모두 어긋납니다.

> [!IMPORTANT]
> **룩(Group 1 Post-Clip 노드)은 프로젝트마다 처음 한 번, 사람이 Resolve 화면에서 직접 설치해야 합니다.**
> Resolve API로는 그룹의 노드 트리에 DRX를 넣을 수 없습니다(호출하면 `False`). 그래서 AI 에이전트도 이 단계만은 대신하지 못합니다.
> 한 번 설치하면 그다음은 자동입니다. 에이전트가 클립을 Group 1에 넣으면 룩이 바로 적용되고, 클립 노드·노출 조정도 API로 처리합니다.
>
> 1. Color 페이지 → Gallery → PowerGrade 앨범에서 `looks/HJK_group1_post.drx`를 **Import**합니다.
> 2. 클립 하나를 오른쪽 클릭 → **Groups → Add into a New Group** → 이름을 `Group 1`로 합니다.
> 3. 노드 편집기 모드를 **Group Post-Clip**으로 바꿉니다.
> 4. Gallery의 스틸을 오른쪽 클릭 → **Apply Grade**를 누릅니다.
>
> PowerGrade 앨범은 모든 프로젝트에서 공유되므로, 다음 프로젝트부터는 2~4번만 하면 됩니다. 자세한 내용은 [docs/group-node-guide.md](docs/group-node-guide.md) 2장을 보세요.

## English summary

> [!WARNING]
> **This repository exists to re-apply the author's (HJK's) personal video style.** It is not a general-purpose preset.
> It **requires paid software:** **DaVinci Resolve Studio** (the free version has no external scripting API) and **Dehancer Pro** (OFX plugin, the core of the look).
> The color pipeline assumes **Sony S-Log3 / S-Gamut3.Cine** footage; for other cameras, change the Input CST. The group look must be installed **once per project by hand** in the Resolve UI. Please read this README before use.

**HJK Style** is a personal travel-film style for **DaVinci Resolve Studio**. It is packaged so that AI coding agents (Claude Code, etc.) can apply it repeatedly through the Resolve scripting API.

- **Color grading:** a two-level node setup.
  - A shared **Group Post-Clip** node tree (10 nodes) sets the overall look. It includes **Dehancer Pro** film emulation and an Output CST to Rec.709 Gamma 2.4.
  - Per-clip node templates (8 nodes) handle clip-to-clip variation: Input CST from Sony S-Log3/S-Gamut3.Cine, NR, contrast, and exposure via CDL Offset.
- **Cut editing:**
  - Static shots run about 5 s each, with varied lengths.
  - In/Out points are chosen by camera-shake analysis.
  - Clips are arranged by shooting date and time of day, with blackouts at mood changes.
  - Cuts are synced to the BGM's actual drum hits (onset detection), not just the beat grid.
- **Tools:** Python scripts for BPM/onset detection, shot-stability analysis, timeline dumps, look measurement, and DRX sanitizing, plus sanitized DRX templates for the clip and group nodes.
- **Requirements:** DaVinci Resolve Studio (paid) and Dehancer Pro (paid). Footage is assumed to be Sony S-Log3/S-Gamut3.Cine; other cameras must change the Input CST.

**Keywords:** DaVinci Resolve Studio, color grading, film look, Dehancer, group node, post-clip group grade, node tree, DRX, PowerGrade, color space transform, CST, Sony S-Log3, S-Gamut3.Cine, DaVinci Wide Gamut, DaVinci Intermediate, Rec.709, cut editing, beat sync, music sync, onset detection, travel video, vlog, Resolve scripting API, Python, Claude Code skill, AI agent

---

## 시작하기

> [!TIP]
> 아래 과정을 사람이 직접 설정하기보다는 **AI 에이전트(Claude Code 등)를 활용하기를 추천합니다.**
> 단, 유료 소프트웨어 설치와 그룹 룩(Group 1) 설치는 사람이 직접 해야 합니다.

1. **필요 환경**
   - DaVinci Resolve Studio 19 이상(ColorSlice 도구 때문). 작성자 환경은 21.2, macOS입니다.
   - Dehancer Pro (OFX)
   - Python 3 + numpy, ffmpeg
   - Resolve Preferences > System > General > **External scripting using: Local**
   - 프로젝트 설정의 색 공간을 아래 [프로젝트 설정](#프로젝트-설정-color-space--transforms) 표대로 맞춥니다.
2. **Group 룩 설치:** [docs/group-node-guide.md](docs/group-node-guide.md) 2장대로 `looks/HJK_group1_post.drx`를 Group Post-Clip에 적용합니다. 프로젝트마다 한 번, UI에서 직접 해야 합니다(위 IMPORTANT 참고).
3. **AI 에이전트에서 쓰기 (Claude Code):**

   ```text
   /plugin marketplace add hjk790-git/HJK_Style
   /plugin install hjk-style@hjk-style
   ```

   설치한 뒤 "HJK Style로 컷 편집해줘", "HJK Style로 Color 편집해줘"처럼 요청합니다. 에이전트는 `docs/style.md`를 먼저 읽고 따릅니다.
4. **사람이 직접 쓰기:** [docs/style.md](docs/style.md)의 1.5절(컬러), 2.5절(컷 편집) 절차를 따릅니다.

## 무엇이 들어 있나

| 경로 | 내용 |
|---|---|
| [docs/style.md](docs/style.md) | **규칙 원본.** 컬러·컷 편집 규칙과 학습 수치 |
| [docs/group-node-guide.md](docs/group-node-guide.md) | **Group 노드(룩) 설치 가이드.** Dehancer 없는 환경 대응 포함 |
| [docs/resolve-api-notes.md](docs/resolve-api-notes.md) | Resolve 스크립팅 API 동작과 함정 |
| [skills/hjk-style/SKILL.md](skills/hjk-style/SKILL.md) | AI 에이전트(Claude Code)용 스킬 |
| `looks/` | DRX 템플릿: Group 1 Post-Clip, Clip 기본형, Clip 어두운 샷용 |
| `tools/` | 분석·확인 스크립트: BPM, 드럼 히트, 흔들림, 타임라인 덤프, 룩 측정, 그룹 확인 |
| `scripts/` | 공개 전 점검, DRX 개인 정보 제거, 커밋 훅 설치 |

## Color 노드 사용법

```
Clip (클립마다):        NR > Input CST > Cont > Y-Curve > Primary > Sky_Blue > Sharpen > Haze
                                   ↓ DaVinci Wide Gamut / DaVinci Intermediate
Group Post-Clip (공통):  Primary > Contrast > Highlight_Red > WB/TINT > SAT_CS > ColorSlice > Dehancer Pro
                         > Output CST > LUMvsSAT > B/Ofs
```

- **전체 톤은 Group Post-Clip에서 정합니다.**
  - 대비, 하이라이트, 화이트 밸런스, 채도, 필름 에뮬레이션(Dehancer), 출력 변환이 모두 여기 있습니다.
  - 같은 그룹의 모든 클립에 똑같이 적용되므로, 룩을 바꾸려면 그룹 노드를 고칩니다.
- **Clip 노드에서는 클립마다의 차이(variation)만 조절합니다.**
  - 노출(Primary의 CDL Offset), 어두운 샷의 노이즈 제거, Y-Curve 정도입니다.
  - 색감 자체는 클립 노드에서 틀지 않습니다.
- **CST는 짝으로 동작합니다.**
  - Clip의 Input CST가 작업 공간(DWG/DI)으로 바꾸고, Group의 Output CST가 Rec.709 Gamma 2.4로 내보냅니다.
  - 그 사이 노드는 모두 작업 공간에서 동작합니다.
- 다른 카메라로 찍은 클립은 Input CST만 바꿉니다(위 IMPORTANT 참고).

### 프로젝트 설정 (Color Space & Transforms)

색 변환은 모두 노드의 CST가 맡습니다. 그래서 프로젝트 색 관리는 **비관리형(DaVinci YRGB)**으로 두고, 타임라인 색 공간을 최종 출력과 같은 Rec.709 Gamma 2.4로 맞춥니다.
`File > Project Settings > Color Management > Color Space & Transforms`

| 항목 | 값 |
|---|---|
| Color science | **DaVinci YRGB** |
| Use separate color space and gamma | 끔 |
| Timeline color space | **Rec.709 Gamma 2.4** |
| Output color space | **Same as Timeline** |

> DaVinci YRGB Color Managed(RCM)나 ACES를 쓰면, Resolve 색 관리와 노드의 CST가 같은 변환을 두 번 하게 되어 색과 노출이 틀어집니다.

## 주의사항

- **원본을 건드리지 않습니다.** 모든 작업은 새 로컬 버전(`Claude_vN`)과 새 타임라인(또는 복제본)에서 합니다.
- **API로 못 하는 것:** 아래는 사람이 UI에서 해야 합니다.
  - 그룹 노드에 DRX 적용
  - 커브·윈도우·Qualifier 값 바꾸기
  - OFX(Dehancer, CST) 파라미터 읽기·쓰기
- **기준 데이터가 적습니다.** 학습 수치는 작성자 작품 1편과 몇 번의 실전 작업에서 나온 경향입니다.
- **SDR(Rec.709 Gamma 2.4)만** 다룹니다.
- **개인 정보:** 이 저장소에는 영상·음악·인물 이미지를 넣지 않습니다. DRX 파일은 개인 경로와 썸네일을 지운 정리본입니다.

## 기여와 업데이트

- 규칙은 이 저장소가 원본입니다. 바뀐 규칙은 `docs/style.md`에 먼저 반영합니다.
- 커밋 전 점검 훅을 켜 두세요. 개인 경로, 이메일, 대용량·미디어 파일, DRX 개인 정보를 막습니다.

  ```bash
  sh scripts/install-hooks.sh
  ```

- **버전과 변경 기록:** 커밋마다 버전을 올리고 [history.md](history.md)에 요약을 남깁니다.
  - 버전명은 커밋한 날짜입니다(`2026.11.29`). 같은 날 두 번째 커밋부터는 `2026.11.29.2`, `2026.11.29.3`처럼 번호를 붙입니다.
  - **자동:** 평소처럼 커밋만 하면 됩니다. pre-commit 훅이 이번 커밋의 변경 내용(추가·삭제·수정한 파일, Markdown 문서는 바뀐 절 제목)을 보고 요약을 써서 새 버전을 만듭니다. `history.md`와 `.claude-plugin/plugin.json`의 버전이 함께 갱신되어 같은 커밋에 들어갑니다.
  - **요약을 직접 쓰고 싶을 때:** 커밋 전에 아래 명령을 실행하면 자동 요약 대신 이 요약을 씁니다.

    ```bash
    python3 scripts/new_version.py "바뀐 내용 요약 1" "요약 2"
    ```

  - 커밋하면 post-commit 훅이 Git 태그 `v<버전>`을 붙입니다. 푸시할 때는 태그도 함께 올립니다(`git push --follow-tags`).
  - 버전을 올리지 않아야 하는 커밋(히스토리 재작성 등)은 `SKIP_VERSION=1 git commit ...`으로 건너뜁니다.
  - `git commit <파일>`처럼 파일을 지정한 커밋은 훅이 추가한 `history.md`가 빠질 수 있습니다. `git add` 후 `git commit`으로 커밋하세요.
- Dehancer가 없는 환경에서 Group DRX가 어떻게 불러와지는지 확인하셨다면 Issue로 알려 주세요.

## 라이선스

- 코드(`tools/`, `scripts/`): MIT License ([LICENSE](LICENSE))
- 문서와 룩(`docs/`, `skills/`, `looks/`): CC BY 4.0
- DaVinci Resolve와 Dehancer는 각 회사의 상표입니다. 이 저장소는 그 회사들과 관계가 없습니다.
