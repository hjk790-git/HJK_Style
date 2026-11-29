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
    # DRX 는 현재 타임라인의 아이템에만, 그리고 그레이드를 비운 버전에만 제대로 적용된다.
    # (AddVersion 은 현재 그레이드를 복사하므로 ResetAllGrades 로 비운다.)
    # 클립에 따라(예: 화면 녹화 파일) 적용되지 않을 수 있어, 노드가 들어올 때까지 다음 클립으로 넘어간다.
    for x in (tl.GetItemListInTrack("video", 1) or [])[:10]:
        cur = x.GetCurrentVersion()["versionName"]
        x.AddVersion("_drx_check", 0)
        x.LoadVersionByName("_drx_check", 0)
        try:
            x.GetNodeGraph().ResetAllGrades()
            x.GetNodeGraph().ApplyGradeFromDRX(path, 0)
            g = x.GetNodeGraph()
            if g.GetNumNodes() > 1:
                print(f"적용한 클립: {x.GetName()}")
                show(g)
                break
        finally:
            x.LoadVersionByName(cur, 0)
            x.DeleteVersionByName("_drx_check", 0)
    else:
        print("DRX를 적용할 수 있는 클립을 찾지 못했습니다(현재 타임라인 V1 앞쪽 10개). "
              "타임라인에 따라 API 적용이 안 될 때가 있으니, 다른 타임라인을 현재 타임라인으로 열고 다시 실행하세요.")
else:
    groups = {g.GetName(): g for g in project.GetColorGroupsList()}
    show(groups[sys.argv[1]].GetPostClipNodeGraph())
