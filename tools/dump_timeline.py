"""실행 중인 Resolve의 현재 프로젝트에서 타임라인 하나를 읽어 JSON으로 저장한다 (읽기 전용).

사용: python3 dump_timeline.py "<타임라인 이름>" <out.json>
"""
import json
import os
import sys

APP = "/Applications/DaVinci Resolve Studio.app/Contents"
os.environ["RESOLVE_SCRIPT_LIB"] = APP + "/Libraries/Fusion/fusionscript.so"
sys.path.append(APP + "/Resources/Developer/Scripting/Modules")
import DaVinciResolveScript as dvr

name, out_path = sys.argv[1], sys.argv[2]
project = dvr.scriptapp("Resolve").GetProjectManager().GetCurrentProject()
timelines = [project.GetTimelineByIndex(i) for i in range(1, project.GetTimelineCount() + 1)]
t = next(x for x in timelines if x.GetName() == name)


def cdl(c):
    return {k: c.get(k) for k in ("Slope", "Offset", "Power", "Saturation")} if c else None


out = {"project": project.GetName(), "timeline": name, "fps": t.GetSetting("timelineFrameRate"),
       "start": t.GetStartFrame(), "end": t.GetEndFrame(), "video": {}, "audio": {}, "groups": {}}

for k in range(1, t.GetTrackCount("video") + 1):
    items = []
    for it in t.GetItemListInTrack("video", k):
        g = it.GetNodeGraph()
        n = g.GetNumNodes() if g else 0
        m = it.GetMediaPoolItem()
        cg = it.GetColorGroup()
        items.append({
            "name": it.GetName(), "start": it.GetStart(), "end": it.GetEnd(), "dur": it.GetDuration(),
            "srcStart": it.GetSourceStartFrame(), "srcEnd": it.GetSourceEndFrame(),
            "speed": it.GetSpeed(), "fades": it.GetFades(), "group": cg.GetName() if cg else None,
            "clipfps": m.GetClipProperty("FPS") if m else None,
            "props": {x: it.GetProperty(x) for x in ("ZoomX", "Pan", "Tilt", "RotationAngle")},
            "nodes": [{"i": i, "label": g.GetNodeLabel(i), "on": g.GetNodeEnabled(i), "tools": g.GetToolsInNode(i),
                       "lut": g.GetLUT(i), "cdl": cdl(it.GetCDL(i))} for i in range(1, n + 1)],
        })
    out["video"][k] = items

for k in range(1, t.GetTrackCount("audio") + 1):
    out["audio"][k] = [{
        "name": it.GetName(), "start": it.GetStart(), "end": it.GetEnd(),
        "srcStart": it.GetSourceStartFrame(), "srcEnd": it.GetSourceEndFrame(), "fades": it.GetFades(),
        "path": it.GetMediaPoolItem().GetClipProperty("File Path") if it.GetMediaPoolItem() else None,
    } for it in t.GetItemListInTrack("audio", k)]

for cg in project.GetColorGroupsList() or []:
    g = cg.GetPostClipNodeGraph()
    out["groups"][cg.GetName()] = [{"i": i, "label": g.GetNodeLabel(i), "on": g.GetNodeEnabled(i),
                                    "tools": g.GetToolsInNode(i), "lut": g.GetLUT(i)}
                                   for i in range(1, g.GetNumNodes() + 1)]

json.dump(out, open(out_path, "w"), ensure_ascii=False, indent=1, default=str)
print(f"{name}: video {[len(v) for v in out['video'].values()]} -> {out_path}")
