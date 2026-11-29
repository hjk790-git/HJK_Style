"""커밋 전 버전 점검 (pre-commit 훅이 실행).

- history.md 가 이번 커밋에 포함되어야 합니다.
- history.md 맨 위 버전 = .claude-plugin/plugin.json 의 version
- 그 버전의 태그(v<버전>)가 아직 없어야 합니다.
준비가 안 되어 있으면 pre-commit 훅이 scripts/new_version.py --auto 로 자동으로 만듭니다. 버전을 올리지 않는 커밋(예: 히스토리 재작성)은 SKIP_VERSION=1 로 건너뜁니다.
"""
import json
import os
import re
import subprocess
import sys

if os.environ.get("SKIP_VERSION") == "1":
    sys.exit(0)
root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
os.chdir(root)
staged = subprocess.run(["git", "diff", "--cached", "--name-only"], capture_output=True, text=True).stdout.split()
problems = []
if "history.md" not in staged:
    problems.append('history.md 가 커밋에 없습니다. python3 scripts/new_version.py "요약" 으로 새 버전을 만드세요.')
m = re.search(r"^## (\d{4}\.\d{2}\.\d{2}(?:\.\d+)?)\b", open("history.md", encoding="utf-8").read(), re.M) if os.path.exists("history.md") else None
ver = json.load(open(".claude-plugin/plugin.json", encoding="utf-8")).get("version")
if not m:
    problems.append("history.md 에 버전 항목(## YYYY.MM.DD)이 없습니다.")
elif m.group(1) != ver:
    problems.append(f"history.md 맨 위 버전({m.group(1)})과 plugin.json version({ver})이 다릅니다.")
if ver and subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/v{ver}"], capture_output=True).returncode == 0:
    problems.append(f"태그 v{ver} 가 이미 있습니다. new_version.py 로 다음 버전을 만드세요.")
readme = subprocess.run(["git", "show", ":README.md"], capture_output=True, text=True).stdout
rv = re.search(r"<!-- version -->(.*?)<!-- /version -->", readme)
if rv and rv.group(1) != ver:
    problems.append(f"README 맨 위 버전({rv.group(1)})과 plugin.json version({ver})이 다릅니다.")
if problems:
    print("버전 점검 실패:\n  " + "\n  ".join(problems))
    sys.exit(1)
print(f"버전 점검 통과 ({ver})")
