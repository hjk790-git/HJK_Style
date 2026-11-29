# 변경 기록 (history)

버전명은 커밋한 날짜입니다(같은 날 두 번째부터 `.2`, `.3`). 최신 버전이 위에 옵니다. 각 버전은 Git 태그 `v<버전>`과 짝입니다.

## 2026.11.29.12

- Group 2 내용 삭제(사용하지 않음): style.md 1.2절을 Group 1 하나로 정리, group-node-guide.md의 Group 2 설명 제거

## 2026.11.29.11

- README: English summary 첫머리에 영어 WARNING 추가(개인 스타일, 유료 소프트웨어 필수, S-Log3 기준, 그룹 룩 수동 설치)
- README: 시작하기에 TIP 추가 — 사람이 직접 설정하기보다 AI 에이전트 활용 권장(유료 소프트웨어·그룹 룩 설치는 사람이 직접)

## 2026.11.29.10

- README: 시작하기 절을 English summary 바로 다음으로 이동(프로젝트 설정 안내 문구를 '아래'로 수정)

## 2026.11.29.9

- README 제목 아래에 버전 표시(커밋마다 자동 갱신)
- new_version.py: README 버전도 함께 갱신(README의 다른 미스테이징 수정은 커밋에 섞이지 않음)
- check_version.py: README 버전과 plugin.json 버전이 다르면 커밋 차단

## 2026.11.29.8

- README: 프로젝트 설정(Color Space & Transforms) 추가 — DaVinci YRGB, 분리 안 함, Timeline Rec.709 Gamma 2.4, Output Same as Timeline, RCM·ACES 사용 시 이중 변환 주의

## 2026.11.29.7

- README: 그룹 룩 설치를 중요 사항(IMPORTANT)으로 추가 — 프로젝트마다 한 번 Resolve UI에서 직접 설치해야 함(API 불가), 설치 4단계와 PowerGrade 공유 팁

## 2026.11.29.6

- Group 1 DRX 교체: 작성자 프로젝트의 최종 Group 1에서 새로 내보낸 정리본(예전 스틸의 Dehancer 노드 안 Custom Curves 제거)
- docs/resolve-api-notes.md: 새 버전의 그레이드 복사, DRX 적용 조건, 스틸로 그룹 DRX 내보내기, App Store판 내보내기 폴더 제약 추가
- tools/check_group.py --drx: 그레이드를 비운 버전에 적용, 실패 시 다음 클립으로 재시도

## 2026.11.29.5

- Dehancer 설정 마무리: Film Developer와 Bloom 아래 패널은 기본값(작성자 확인), TODO 제거

## 2026.11.29.4

- Dehancer Pro 7.4.0 설정값 기입(docs/group-node-guide.md 4장): Input, Film(Fujicolor Pro 400H), Film Compression, Expand, Print(Fujifilm 3513), Color Head, Film Grain(꺼짐), Halation, Bloom
- 3.3절과 노드 표의 Dehancer 설명을 실제 설정에 맞게 수정
- 남은 TODO: Film Developer, Bloom 아래 패널

## 2026.11.29.3

- 커밋 시 버전 자동 생성: pre-commit 훅이 변경 내용(파일, Markdown 절 제목)을 보고 history.md 요약과 버전을 자동으로 만듦
- new_version.py --auto 모드 추가, 직접 요약을 쓰면 그 요약을 우선 사용
- README 버전 관리 설명 갱신

## 2026.11.29.2

- 버전 관리 도입: 버전명은 커밋 날짜(같은 날은 .2, .3), Git 태그 v<버전>
- history.md 추가, 커밋마다 요약 기록
- scripts/new_version.py(버전·기록 갱신), scripts/check_version.py(pre-commit 점검), post-commit 자동 태그
- README에 버전 관리 방법 추가

## 2026.11.29

- 첫 공개 초안: README(개인 스타일·유료 소프트웨어 경고, S-Log3 Input CST 안내, 영어 요약), docs(style, group-node-guide, resolve-api-notes)
- looks/: 개인 정보를 지운 DRX 템플릿 3개(Group 1 Post-Clip, Clip 기본형, Clip 어두운 샷용)
- tools/: beats, accents, stability, dump_timeline, measure_look, check_group, resolve_conn
- scripts/: 공개 전 점검(check_publish), DRX 정리(sanitize_drx), 훅 설치
- Claude Code 플러그인 설정과 hjk-style 스킬

