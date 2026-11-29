# 변경 기록 (history)

버전명은 커밋한 날짜입니다(같은 날 두 번째부터 `.2`, `.3`). 최신 버전이 위에 옵니다. 각 버전은 Git 태그 `v<버전>`과 짝입니다.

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

