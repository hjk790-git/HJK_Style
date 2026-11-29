"""새 버전을 만든다: 오늘 날짜로 버전명을 정하고 history.md 와 .claude-plugin/plugin.json 을 갱신한다.

사용:
    python3 scripts/new_version.py "요약 1" "요약 2" ...
버전 규칙:
    - 오늘 첫 커밋: YYYY.MM.DD (예: 2026.11.29)
    - 같은 날 두 번째부터: YYYY.MM.DD.2, YYYY.MM.DD.3 ...
    - 이미 있는 태그(v...)와 history.md 의 버전을 보고 다음 번호를 정한다.
그다음 평소처럼 git add / git commit 하면, 커밋 뒤 post-commit 훅이 태그 v<버전>을 붙인다.
"""
import datetime
import json
import os
import re
import subprocess
import sys

root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
os.chdir(root)
if len(sys.argv) < 2:
    sys.exit('사용: python3 scripts/new_version.py "요약 1" "요약 2" ...')

today = datetime.date.today().strftime("%Y.%m.%d")
hist_path = "history.md"
hist = open(hist_path, encoding="utf-8").read() if os.path.exists(hist_path) else ""
tags = subprocess.run(["git", "tag", "--list", f"v{today}*"], capture_output=True, text=True).stdout.split()
used = {t[1:] for t in tags} | set(re.findall(rf"^## ({re.escape(today)}(?:\.\d+)?)\b", hist, re.M))
version, n = today, 1
while version in used:
    n += 1
    version = f"{today}.{n}"

entry = f"## {version}\n\n" + "".join(f"- {s}\n" for s in sys.argv[1:]) + "\n"
header = "# 변경 기록 (history)\n\n버전명은 커밋한 날짜입니다(같은 날 두 번째부터 `.2`, `.3`). 최신 버전이 위에 옵니다. 각 버전은 Git 태그 `v<버전>`과 짝입니다.\n\n"
body = hist[len(header):] if hist.startswith(header) else hist
open(hist_path, "w", encoding="utf-8").write(header + entry + body)

pj = ".claude-plugin/plugin.json"
data = json.load(open(pj, encoding="utf-8"))
data["version"] = version
open(pj, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
subprocess.run(["git", "add", hist_path, pj])
print(version)
