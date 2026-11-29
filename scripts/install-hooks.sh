#!/bin/sh
# 이 저장소에서 커밋할 때마다 scripts/check_publish.py 가 실행되도록 설정합니다.
cd "$(git rev-parse --show-toplevel)" && git config core.hooksPath .githooks && echo "pre-commit 훅 활성화: .githooks/pre-commit"
