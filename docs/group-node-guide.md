# Group 노드 가이드 (HJK Style의 핵심)

HJK Style의 룩은 **Group 1의 Post-Clip 노드 10개**에 들어 있습니다. 이 문서는 그 노드를 내 프로젝트에 설치하는 방법입니다. Dehancer가 없는 환경에서도 노드 구성을 같게 만드는 방법을 함께 설명합니다.

- 파일: [`looks/HJK_group1_post.drx`](../looks/HJK_group1_post.drx)
- 필요 환경: DaVinci Resolve Studio 19 이상(ColorSlice 도구 때문). 작성자 환경은 21.2입니다.
- 필요 플러그인: Dehancer Pro (OFX, 유료). 작성자 환경은 7.4.0입니다.

## 1. 노드 구성

신호는 왼쪽에서 오른쪽으로 흐릅니다. 1~7번은 DaVinci Wide Gamut / DaVinci Intermediate 작업 공간, 8번에서 Rec.709 Gamma 2.4로 바뀌고, 9~10번은 출력 공간에서 동작합니다.

| # | 라벨 | 도구 | 역할 | 기본 상태 |
|---|---|---|---|---|
| 1 | Primary | Primary Offset | 그룹 전체 노출·색 오프셋 | 켜짐 |
| 2 | Contrast | Log Grade | 전체 대비 | 켜짐 |
| 3 | Highlight_Red | Custom Curves + Key | 하이라이트의 붉은 기 조정 | 켜짐 |
| 4 | WB/TINT | HDR 휠 | 화이트 밸런스와 틴트 | 켜짐 |
| 5 | SAT_CS | ColorSlice | 채도 | 켜짐 |
| 6 | ColorSlice | ColorSlice | 색상별 밀도·채도 | 켜짐 |
| 7 | **Dehancer Pro** | OFX: Dehancer Pro (+ Custom Curves) | 필름 에뮬레이션(필름 톤, 할레이션, 블룸 등) | 켜짐 |
| 8 | Output CST | OFX: Color Space Transform | DWG / DI → Rec.709 Gamma 2.4 | 켜짐 |
| 9 | LUMvsSAT | Lum vs Sat 커브 | 밝기별 채도 미세 조정 | 켜짐 |
| 10 | B/Ofs | HDR 휠 | 블랙 오프셋(Group 2에서만 켬) | **꺼짐** |

- Clip 쪽 Input CST(S-Log3 / S-Gamut3.Cine → DWG / DI)와 8번 Output CST가 짝입니다. 다른 카메라를 쓰면 Clip 쪽 Input CST만 바꿉니다.
- Group 2는 같은 구성에서 10번 B/Ofs를 켜고, 2번 Contrast를 비운 변형입니다.

## 2. 설치 (Resolve UI에서)

> API로는 그룹 Post-Clip에 DRX를 적용할 수 없습니다(`ColorGroup.GetPostClipNodeGraph().ApplyGradeFromDRX()`가 `False`를 돌려줌, Resolve 21.2에서 확인). 그래서 그룹 설치는 사람이 UI에서 한 번 해야 합니다. 그 뒤의 클립 작업은 에이전트가 API로 할 수 있습니다.

1. **Color** 페이지에서 Gallery를 엽니다.
2. PowerGrade 앨범에서 오른쪽 클릭 → **Import** → `looks/HJK_group1_post.drx`를 고릅니다.
3. 타임라인에서 클립 하나를 오른쪽 클릭 → **Groups → Add into a New Group** → 이름을 `Group 1`로 합니다.
4. 노드 편집기 위쪽 모드 메뉴에서 **Group Post-Clip**을 고릅니다.
5. Gallery의 가져온 스틸을 오른쪽 클릭 → **Apply Grade**를 누릅니다.
6. 노드 10개가 위 표와 같은 순서로 보이는지 확인합니다. 아래 명령으로도 확인할 수 있습니다.

   ```bash
   python3 tools/check_group.py "Group 1"
   ```

> 2~5단계의 메뉴 이름은 Resolve 버전에 따라 조금 다를 수 있습니다. 결과(Group Post-Clip에 노드 10개)가 같으면 됩니다.

## 3. Dehancer가 없는 환경

목표는 **Dehancer가 없어도 노드 구성(순서, 라벨, 나머지 9개 노드의 값)은 같게 만들고, Dehancer를 설치하면 7번 노드만 채우면 되게** 하는 것입니다.

> 작성자는 Dehancer가 설치된 환경에서만 검증했습니다. 미설치 환경에서 Resolve가 어떻게 표시하는지는 버전에 따라 다를 수 있습니다. 확인한 결과를 Issue로 알려 주시면 이 문서에 반영합니다.

### 3.1 먼저 DRX를 그대로 적용해 봅니다

2장대로 적용합니다. 일반적으로 Resolve는 설치되지 않은 OFX가 들어 있는 그레이드를 불러오면 다음처럼 동작합니다.
- 노드와 라벨은 남고, 해당 OFX는 "플러그인 없음"으로 표시되며 효과가 적용되지 않습니다(영상은 그대로 통과).
- 나머지 9개 노드는 정상으로 동작합니다.

이렇게 되면 그대로 쓰면 됩니다. 나중에 Dehancer를 설치하면 같은 노드가 저장된 설정으로 다시 동작하는지 확인합니다.

### 3.2 7번 노드가 빠지거나 오류가 나면

1. 6번 ColorSlice와 8번 Output CST 사이에 **빈 Serial 노드**를 하나 넣습니다.
2. 노드 라벨을 `Dehancer Pro`로 정합니다.
3. 빈 노드는 영상을 바꾸지 않으므로, 이 상태로도 나머지 룩(대비, 하이라이트, 채도, ColorSlice, CST)은 그대로 적용됩니다.
4. Dehancer를 설치한 뒤 이 노드에 Dehancer Pro OFX를 끌어다 놓고, 아래 4장의 설정을 넣습니다.

### 3.3 Dehancer 없이 보이는 차이

- 필름 톤 곡선과 필름 색 반응(Fujicolor Pro 400H → Fujifilm 3513 프린트), 필름 압축, Color Head 톤, 할레이션, 블룸이 빠집니다. 그레인은 원래 꺼져 있어 차이가 없습니다.
- 그래서 1.4절(docs/style.md)의 측정값보다 대비와 색 분리가 달라집니다. 이 상태의 결과물을 HJK Style 완성본으로 보지 않습니다.

## 4. Dehancer Pro 설정값

API로는 OFX 설정을 읽을 수 없어서, 작성자의 Resolve 화면(Dehancer Pro 7.4.0, Group 1의 7번 노드)을 보고 옮겨 적었습니다. 표에 없는 값은 Dehancer 기본값입니다.

**핵심 요약:** Fujicolor Pro 400H 네거티브 → Film Compression(Impact 30) → Fujifilm 3513 프린트, Color Head로 그림자 −10·하이라이트 +5 톤, 할레이션 70, 블룸 30. 그레인은 **꺼져 있습니다.**

### Input

| 항목 | 값 |
|---|---|
| Source | **DVR WG/Intermediate** (작업 공간 그대로 입력. Vendor/Camera/Format은 선택 안 함) |
| Exposure Comp. | 0.000 |
| Temperature Comp. | 0.0 |
| Tint Comp. | 0.0 |
| Defringe / Defringe Radius | 50.0 / 50.0 |
| Defringe Enabled | 꺼짐 |

> Source가 `DVR WG/Intermediate`이므로, Dehancer 앞의 노드는 모두 DaVinci Wide Gamut / DaVinci Intermediate 공간이어야 합니다. 카메라가 바뀌어도 이 값은 그대로 두고, Clip의 Input CST만 바꿉니다.

### Film

| 항목 | 값 |
|---|---|
| Profile | **Fujicolor Pro 400H** |
| Push/Pull (Ev) | 0.000 |
| Enabled | 켜짐 |

### Film Compression

| 항목 | 값 |
|---|---|
| Impact | **30.0** |
| White Point | 100.0 |
| Tonal Range | 30.0 |
| Color Density | 50.0 |
| Enabled | 켜짐 |

### Expand

| 항목 | 값 |
|---|---|
| Black Point | 0.00 |
| White Point | 100.0 |
| Color Mode | Normal |
| Enabled | 켜짐 |

### Print

| 항목 | 값 |
|---|---|
| Profile | **Fujifilm 3513 Print film** |
| Target White | 0.000 |
| Exposure (Ev) | 0.000 |
| Tonal Contrast | 0.0 |
| Color Density | 0.0 |
| Saturation | 100.0 |
| Analogue Range Limiter | 꺼짐 |
| Enabled | 켜짐 |

### Color Head

| 항목 | 값 |
|---|---|
| Yellow − Blue | 0.0 |
| Magenta − Green | 0.0 |
| Cyan − Red | 0.0 |
| Gang | 꺼짐 |
| Shadows Tone | **−10.0** |
| Midtones Tone | 0.0 |
| Highlights Tone | **+5.0** |
| Preserve Exposure | 100.0 |
| Impact | 100.0 |
| Enabled | 켜짐 |

### Film Grain

| 항목 | 값 |
|---|---|
| Profile | 65 mm ISO 250 |
| Amount | 15.0 |
| Enabled | **꺼짐** (켤 때 쓰는 값만 저장되어 있음) |

### Halation

| 항목 | 값 |
|---|---|
| Profile | 65 mm / 70 mm |
| Amplify | **70.0** |
| Mask Mode | 꺼짐 |
| Enabled | 켜짐 |

### Bloom

| 항목 | 값 |
|---|---|
| Profile | 35 mm / Super 35 |
| Amplify | **30.0** |
| Mask Mode | 꺼짐 |
| Enabled | 켜짐 |

### 아직 옮기지 못한 패널

스크린샷에서 접혀 있었거나 화면 밖이라 값을 확인하지 못했습니다.
- **Film Developer**: 패널이 접혀 있어 값이 보이지 않습니다.
- **Bloom 아래 패널**(Vignette, Gate Weave 등이 있다면): 화면에 없었습니다.

(TODO: 작성자가 펼친 화면을 보고 추가)

## 5. 그룹 DRX를 갱신할 때

1. Resolve에서 Group 1 클립을 고르고 노드 편집기를 **Group Post-Clip** 모드로 둡니다.
2. 뷰어에서 오른쪽 클릭 → **Grab Still** → Gallery에서 스틸을 오른쪽 클릭 → **Export**(DRX)합니다.
3. 공개 전에 개인 정보를 지웁니다.

   ```bash
   python3 scripts/sanitize_drx.py <내보낸.drx> looks/HJK_group1_post.drx
   ```

4. `python3 tools/check_group.py --drx looks/HJK_group1_post.drx`로 노드 10개가 들어 있는지 확인한 뒤 커밋합니다.
