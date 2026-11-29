"""Group Post-Clip 노드 구성을 확인한다.

사용:
    python3 tools/check_group.py "Group 1"          # 프로젝트의 그룹 노드 목록
    python3 tools/check_group.py --drx <file.drx>   # DRX 안의 노드 목록 (현재 타임라인 첫 클립의 임시 버전에 적용해 읽고 지움)
HJK Style Group 1 은 노드 10개(Primary ... Dehancer Pro, Output CST, LUMvsSAT, B/Ofs)여야 한다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resolve_conn import project  # noqa: E402

EXPECTED = ["Primary", "Contrast", "Highlight_Red", "WB/TINT", "SAT_CS", "ColorSlice", "Dehancer Pro",
            "Output CST", "LUMvsSAT", "B/Ofs"]


def show(g):
    labels = []
    for i in range(1, g.GetNumNodes() + 1):
        tools = [str(t) for t in (g.GetToolsInNode(i) or [])]
        labels.append(g.GetNodeLabel(i))
        print(f"{i:2} {g.GetNodeLabel(i):14} {'on ' if g.GetNodeEnabled(i) else 'off'}  {', '.join(tools)}")
    print("OK: HJK Group 1 구성과 같음" if labels == EXPECTED else f"주의: 기대 구성과 다름 (기대: {EXPECTED})")


if sys.argv[1] == "--drx":
    path = os.path.abspath(sys.argv[2])
    tl = project.GetCurrentTimeline()
    x = tl.GetItemListInTrack("video", 1)[0]
    cur = x.GetCurrentVersion()["versionName"]
    x.AddVersion("_drx_check", 0)
    x.LoadVersionByName("_drx_check", 0)
    try:
        ok = x.GetNodeGraph().ApplyGradeFromDRX(path, 0)
        print("apply:", ok)
        show(x.GetNodeGraph())
    finally:
        x.LoadVersionByName(cur, 0)
        x.DeleteVersionByName("_drx_check", 0)
else:
    groups = {g.GetName(): g for g in project.GetColorGroupsList()}
    show(groups[sys.argv[1]].GetPostClipNodeGraph())
