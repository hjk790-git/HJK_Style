"""새 버전을 만든다: 오늘 날짜로 버전명을 정하고 history.md 와 .claude-plugin/plugin.json 을 갱신한다.

사용:
    python3 scripts/new_version.py "요약 1" "요약 2" ...   # 요약을 직접 쓸 때 (커밋 전에 실행)
    python3 scripts/new_version.py --auto                  # 스테이징된 변경을 보고 요약을 자동으로 씀
                                                           # (pre-commit 훅이 커밋마다 실행)
버전 규칙:
    - 오늘 첫 커밋: YYYY.MM.DD (예: 2026.11.29)
    - 같은 날 두 번째부터: YYYY.MM.DD.2, YYYY.MM.DD.3 ...
    - 이미 있는 태그(v...)와 history.md 의 버전을 보고 다음 번호를 정한다.
커밋 뒤에는 post-commit 훅이 태그 v<버전>을 붙인다.
"""
import datetime
import json
import os
import re
import subprocess
import sys

HIST, PJ, README = "history.md", ".claude-plugin/plugin.json", "README.md"
HEADER = ("# 변경 기록 (history)\n\n버전명은 커밋한 날짜입니다(같은 날 두 번째부터 `.2`, `.3`). "
          "최신 버전이 위에 옵니다. 각 버전은 Git 태그 `v<버전>`과 짝입니다.\n\n")


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def changed_headings(path):
    """스테이징된 Markdown 파일에서 바뀐 줄이 속한 절 제목들."""
    new = git("show", f":{path}").splitlines()
    heads, cur = [], None
    for i, line in enumerate(new, 1):
        if re.match(r"^#{1,4} ", line):
            cur = line.lstrip("#").strip()
        heads.append(cur)
    lines = set()
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", git("diff", "--cached", "-U0", "--", path), re.M):
        start, cnt = int(m.group(1)), int(m.group(2) or 1)
        lines.update(range(start, start + max(cnt, 1)))
    out = []
    for n in sorted(lines):
        h = heads[n - 1] if 0 < n <= len(heads) else None
        if h and h not in out:
            out.append(h)
    return out


def auto_summary():
    items = []
    stat = {p: (a, d) for a, d, p in (l.split("\t", 2) for l in git("diff", "--cached", "--numstat").splitlines() if l)}
    for line in git("diff", "--cached", "--name-status", "-M").splitlines():
        parts = line.split("\t")
        st, path = parts[0], parts[-1]
        if path in (HIST, PJ) and st.startswith("M"):
            continue                                    # 버전 파일 자체는 요약에서 뺌
        if st.startswith("A"):
            items.append(f"추가: `{path}`")
        elif st.startswith("D"):
            items.append(f"삭제: `{path}`")
        elif st.startswith("R"):
            items.append(f"이름 변경: `{parts[1]}` → `{path}`")
        else:
            if path.endswith(".md"):
                h = changed_headings(path)
                items.append(f"수정: `{path}`" + (f" — {', '.join(h[:6])}" + (" 외" if len(h) > 6 else "") if h else ""))
            else:
                a, d = stat.get(path, ("?", "?"))
                items.append(f"수정: `{path}` (+{a} / −{d}줄)")
    return items or ["변경 파일 없음"]


def next_version(hist):
    today = datetime.date.today().strftime("%Y.%m.%d")
    used = {t[1:] for t in git("tag", "--list", f"v{today}*").split()}
    used |= set(re.findall(rf"^## ({re.escape(today)}(?:\.\d+)?)\b", hist, re.M))
    version, n = today, 1
    while version in used:
        n += 1
        version = f"{today}.{n}"
    return version


def main():
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    if len(sys.argv) < 2:
        sys.exit('사용: python3 scripts/new_version.py "요약 1" ... | --auto')
    summary = auto_summary() if sys.argv[1] == "--auto" else sys.argv[1:]
    hist = open(HIST, encoding="utf-8").read() if os.path.exists(HIST) else ""
    version = next_version(hist)
    body = hist[len(HEADER):] if hist.startswith(HEADER) else hist
    entry = f"## {version}\n\n" + "".join(f"- {s}\n" for s in summary) + "\n"
    open(HIST, "w", encoding="utf-8").write(HEADER + entry + body)
    data = json.load(open(PJ, encoding="utf-8"))
    data["version"] = version
    open(PJ, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    subprocess.run(["git", "add", HIST, PJ])
    set_readme_version(version)
    print(version)


def set_readme_version(version):
    """README 맨 위의 <!-- version -->...<!-- /version --> 을 바꾼다.
    작업 트리와 스테이징 영역을 따로 고쳐서, README 의 다른 미스테이징 수정은 커밋에 섞이지 않게 한다."""
    pat = re.compile(r"(<!-- version -->).*?(<!-- /version -->)")
    rep = rf"\g<1>{version}\g<2>"
    if os.path.exists(README):
        s = open(README, encoding="utf-8").read()
        open(README, "w", encoding="utf-8").write(pat.sub(rep, s))
    staged = subprocess.run(["git", "show", f":{README}"], capture_output=True)
    if staged.returncode == 0:
        new = pat.sub(rep, staged.stdout.decode("utf-8")).encode("utf-8")
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=new, capture_output=True).stdout.decode().strip()
        mode = git("ls-files", "-s", README).split()[0]
        subprocess.run(["git", "update-index", "--cacheinfo", f"{mode},{blob},{README}"])


main()
