"""공개 저장소에 올리기 전 점검: 개인 경로, 이메일, 대용량·미디어 파일, DRX 개인 정보, 커밋 작성자 이메일.

사용:
    python3 scripts/check_publish.py            # 스테이징된 파일 점검 (pre-commit 훅이 실행)
    python3 scripts/check_publish.py --all      # 저장소의 추적 파일 전체 점검
문제가 있으면 목록을 출력하고 종료 코드 1로 끝납니다.
허용 목록: .publish-allow 파일에 한 줄씩 정규식(파일:내용)으로 적으면 그 항목은 통과시킵니다.
"""
import os
import re
import subprocess
import sys

MAX_BYTES = 5 * 1024 * 1024
MEDIA = re.compile(r"\.(mov|mp4|mxf|webm|mkv|wav|flac|mp3|aac|m4a|braw|r3d|ari|dng|jpe?g|png|tiff?|exr)$", re.I)
TEXT_PATTERNS = {
    "개인 경로": re.compile(r"/Users/(?!<|\{|\$|you\b|USER\b|username\b)[A-Za-z0-9._-]+|/Volumes/[^\s\"'`)]+|[A-Za-z]:\\Users\\[^\\\s]+", re.I),
    "이메일": re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
}
DRX_PRIVATE = re.compile(r"<(GalleryPath|SrcHint|CreateTime)>[^<]+</|<ClipThumbnails>\s*<", re.S)


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def allowed(rule_lines, where):
    return any(re.search(r, where) for r in rule_lines)


def main():
    root = git("rev-parse", "--show-toplevel").strip()
    os.chdir(root)
    allow = []
    if os.path.exists(".publish-allow"):
        allow = [l.strip() for l in open(".publish-allow", encoding="utf-8") if l.strip() and not l.startswith("#")]
    if "--all" in sys.argv:
        files = git("ls-files").split("\n")
    else:
        files = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").split("\n")
    files = [f for f in files if f and os.path.isfile(f)]
    problems = []
    for f in files:
        size = os.path.getsize(f)
        if size > MAX_BYTES:
            problems.append(f"{f}: 대용량 파일 {size / 1e6:.1f}MB (한도 {MAX_BYTES / 1e6:.0f}MB)")
        if MEDIA.search(f) and not allowed(allow, f):
            problems.append(f"{f}: 영상·음악·이미지 파일 (인물·저작물 포함 여부 확인 후 .publish-allow 에 등록)")
        try:
            text = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        if f.lower().endswith(".drx") and DRX_PRIVATE.search(text):
            problems.append(f"{f}: DRX에 개인 정보(GalleryPath/SrcHint/썸네일)가 남아 있음 → scripts/sanitize_drx.py")
        for name, pat in TEXT_PATTERNS.items():
            for n, line in enumerate(text.splitlines(), 1):
                for m in pat.finditer(line):
                    where = f"{f}:{m.group(0)}"
                    if f == "scripts/check_publish.py" or allowed(allow, where):
                        continue
                    problems.append(f"{f}:{n}: {name} '{m.group(0)}'")
    # 커밋 작성자 이메일 (공개 저장소에서는 GitHub noreply 권장)
    ident = git("var", "GIT_AUTHOR_IDENT")
    m = re.search(r"<([^>]+)>", ident)
    if m and not m.group(1).endswith("users.noreply.github.com") and os.environ.get("ALLOW_AUTHOR_EMAIL") != "1":
        problems.append(f"커밋 작성자 이메일 '{m.group(1)}'이 공개됩니다. GitHub noreply 주소를 쓰거나 ALLOW_AUTHOR_EMAIL=1 로 허용하세요.")
    if problems:
        print("공개 전 점검에서 문제가 발견되었습니다:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"공개 전 점검 통과 ({len(files)}개 파일)")


main()
