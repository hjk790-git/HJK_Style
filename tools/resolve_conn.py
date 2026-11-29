"""DaVinci Resolve Studio 스크립팅 연결 도우미.

사용:
    import sys; sys.path.insert(0, "tools")
    from resolve_conn import resolve, project, timeline
    tl = timeline("My Timeline")

Resolve Studio가 실행 중이어야 하고, Preferences > System > General > External scripting using = Local 이어야 합니다.
경로는 환경변수 RESOLVE_SCRIPT_API / RESOLVE_SCRIPT_LIB 가 있으면 그것을, 없으면 OS별 기본 위치를 씁니다.
"""
import os
import sys

_DEFAULTS = {
    "darwin": ("/Applications/DaVinci Resolve Studio.app/Contents/Resources/Developer/Scripting",
               "/Applications/DaVinci Resolve Studio.app/Contents/Libraries/Fusion/fusionscript.so"),
    "win32": (r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting",
              r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll"),
    "linux": ("/opt/resolve/Developer/Scripting", "/opt/resolve/libs/Fusion/fusionscript.so"),
}
_api, _lib = _DEFAULTS.get(sys.platform, _DEFAULTS["linux"])
os.environ.setdefault("RESOLVE_SCRIPT_API", _api)
os.environ.setdefault("RESOLVE_SCRIPT_LIB", _lib)
sys.path.append(os.path.join(os.environ["RESOLVE_SCRIPT_API"], "Modules"))
import DaVinciResolveScript as dvr  # noqa: E402

resolve = dvr.scriptapp("Resolve")
if resolve is None:
    raise SystemExit("Resolve에 연결할 수 없습니다. Resolve Studio 실행 여부와 External scripting 설정을 확인하세요.")
project = resolve.GetProjectManager().GetCurrentProject()


def timeline(name):
    """이름으로 타임라인을 찾는다."""
    for i in range(1, project.GetTimelineCount() + 1):
        t = project.GetTimelineByIndex(i)
        if t.GetName() == name:
            return t
    raise KeyError(f"타임라인 없음: {name}")
