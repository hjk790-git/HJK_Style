"""DRX(PowerGrade/스틸) 파일에서 개인 정보를 지운 공개용 사본을 만든다.

지우는 것: GalleryPath(개인 경로), SrcHint(원본 클립·타임라인 이름), RecTC/SrcTC(타임코드), CreateTime, ClipThumbnails(원본 영상 썸네일)
그레이드 데이터(노드, 설정)는 건드리지 않는다.

사용: python3 scripts/sanitize_drx.py <in.drx> <out.drx>
"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read()
out = src
for tag in ("GalleryPath", "SrcHint", "CreateTime"):
    out = re.sub(rf"<{tag}>[^<]*</{tag}>", f"<{tag}/>", out)
for tag in ("RecTC", "SrcTC"):
    out = re.sub(rf"<{tag}>[^<]*</{tag}>", f"<{tag}>00:00:00:00</{tag}>", out)
out = re.sub(r"<ClipThumbnails>.*?</ClipThumbnails>", "<ClipThumbnails/>", out, flags=re.S)
open(sys.argv[2], "w", encoding="utf-8").write(out)
print(f"{sys.argv[1]}: {len(src)} -> {len(out)} bytes")
