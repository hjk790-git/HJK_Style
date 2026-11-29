# DaVinci Resolve 스크립팅 API 메모

HJK Style 작업 중에 확인한 동작과 함정입니다. 확인 환경: DaVinci Resolve Studio 21.2 (macOS), Python 3.12.

## 연결

- `tools/resolve_conn.py`를 씁니다. Resolve Studio가 실행 중이어야 하고, Preferences > System > General > **External scripting using: Local**이어야 합니다.
- 무료판 DaVinci Resolve는 외부 스크립팅을 지원하지 않습니다.
- macOS App Store판은 샌드박스 때문에 LUT 폴더가 `~/Library/Containers/com.blackmagic-design.DaVinciResolveAppStore/Data/Library/Application Support/LUT/`에 있고, 일부 MCP 도구의 파일 쓰기가 막힙니다.

## 그레이드

| 동작 | 결과 |
|---|---|
| `TimelineItem.GetNodeGraph().ApplyGradeFromDRX(path, 0)` | 클립 그래프에 DRX 적용 가능 |
| `ColorGroup.GetPostClipNodeGraph().ApplyGradeFromDRX(...)` | **안 됨** (`False`). 그룹 룩은 UI에서 설치 |
| 이미 그레이드가 있는 버전에 DRX 덮어쓰기 | `True`를 돌려주고도 적용 안 될 때가 있음. 적용 뒤 `GetNumNodes`/`GetNodeEnabled`로 확인하고 다시 시도 |
| `AddVersion(name, 0)` 직후의 새 버전 | 비어 있지 않고 현재 그레이드가 복사됨. 깨끗하게 시작하려면 `NodeGraph.ResetAllGrades()` |
| DRX 적용이 되는 대상 | 현재 타임라인의 아이템에서 됨. 타임라인·클립(예: 화면 녹화 파일)에 따라 `True`를 돌려주고도 빈 노드 하나만 남을 때가 있음(원인 미확인) |
| `Timeline.GrabStill()` → `GalleryStillAlbum.ExportStills([still], dir, prefix, "drx")` | 그룹 노드는 `*.POST.drx`로 따로 나옴. 그룹 룩을 DRX로 내보내는 유일한 API 경로. 플레이헤드를 그룹 클립 위에 두고 Color 페이지에서 실행 |
| `ExportStills` 대상 폴더 | App Store판은 샌드박스 때문에 임시 폴더(`/private/tmp` 등)에 쓰지 못함. `True`를 돌려주고도 파일이 안 생김. 사용자 문서·외장 디스크 폴더를 씀 |
| `TimelineItem.GetCDL(5)` | 정수 노드 번호로 호출해야 값이 나옴(`{"NodeIndex": 5}` 형태는 `None`) |
| `TimelineItem.SetCDL({"NodeIndex": "5", "Slope": "1 1 1", "Offset": "o o o", "Power": "1 1 1", "Saturation": "1"})` | 문자열 값으로 설정 |
| `TimelineItem.CopyGrades([targets])` | 현재 버전을 대상의 현재 버전에 복사. 타임라인 사이에서도 됨 |
| `AddVersion(name, 0)` → `LoadVersionByName(name, 0)` | 원본을 건드리지 않고 새 로컬 버전에서 작업 |
| `NodeGraph.GetToolsInNode(i)` | 노드 안 도구 이름(OFX 이름과 버전 포함) |
| 커브, 윈도우, Qualifier, OFX 파라미터 | API로 읽고 쓸 수 없음 |
| `Timeline.ExportFrame(frame, {"outputType": "encodedString", "format": "png", "maxDimension": 384})` | 그레이드가 적용된 프레임을 PNG로 받음(가끔 실패하므로 재시도) |
| `Gallery.GetGalleryPowerGradeAlbums()[0].ExportStills(stills, dir, prefix, "drx")` | PowerGrade 스틸을 DRX로 내보내기 |

## 편집

| 동작 | 결과 |
|---|---|
| `MediaPoolItem.GetMarkInOut()` | Out은 그 프레임을 **포함**. `AppendToTimeline`의 `endFrame`에는 Out + 1을 넣음 |
| `MediaPool.AppendToTimeline([{mediaPoolItem, startFrame, endFrame, recordFrame, mediaType, trackIndex}])` | `startFrame`/`endFrame`은 소스 프레임. `mediaType` 1 = 영상만, 2 = 오디오만 |
| 23.976fps 소스 → 47.952fps 타임라인 | 소스 1프레임 = 타임라인 2프레임. API로 붙이면 홀수 위치·홀수 길이를 정확히 못 만듦 |
| `TimelineItem.SetRightOffset(n)` / `SetLeftOffset(n)` | 타임라인 프레임 단위 트림. 홀수 경계를 맞출 때 씀. `SetLeftOffset`은 시작점도 함께 움직임 |
| `TimelineItem.SetFades({"FadeIn": f, "FadeOut": f})` | 영상·오디오 아이템 페이드(프레임) |
| `TimelineItem.SetProperty("AudioVolume", dB)` | 클립 볼륨 |
| `Timeline.DuplicateTimeline(name)` | 백업·복제. 그레이드도 함께 복제됨 |
| `Timeline.DeleteClips(items, False)` | 리플 없이 삭제 |
| `InsertFusionTitleIntoTimeline("Text+")` | 플레이헤드 위치, V1에 들어감. 길이는 기본 5초보다 늘릴 수 없음 |

## 기타

- 작업 스크립트 이름을 표준 라이브러리 모듈 이름(`bisect.py` 등)으로 짓지 않습니다. numpy 등이 그 파일을 대신 불러옵니다.
- 오래 걸리는 렌더 측정(샷 수 × 프레임)은 백그라운드로 돌립니다. NR이 켜진 샷은 렌더가 느립니다.
