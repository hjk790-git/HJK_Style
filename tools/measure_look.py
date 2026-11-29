"""렌더본에서 샷마다 중간 프레임을 뽑아 톤과 색 균형을 측정한다.

사용: python3 measure_look.py <timeline.json> <렌더 영상> [contact.jpg]
  timeline.json 은 dump_timeline.py 의 출력. 렌더본은 그 타임라인을 처음부터 렌더한 파일이어야 한다.
  세 번째 인자를 주면 전체 샷의 컨택트 시트를 저장한다.
"""
import json
import subprocess
import sys

import numpy as np

tl, video = json.load(open(sys.argv[1])), sys.argv[2]
fps = float(tl["fps"])
W, H = 480, 270
rows, thumbs = [], []

for c in tl["video"]["1"]:
    t = (c["start"] + c["end"]) / 2 / fps
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                          "-vf", f"scale={W}:{H}:flags=area,format=rgb48le", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint16).reshape(H, W, 3).astype(float) / 65535
    thumbs.append(a)
    Y = a @ [0.2126, 0.7152, 0.0722]
    mx, mn = a.max(2), a.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)

    def bal(mask):  # [따뜻함 R-B, 녹색 G-(R+B)/2] x100
        s = a[mask]
        return [(s[:, 0] - s[:, 2]).mean() * 100, (s[:, 1] - (s[:, 0] + s[:, 2]) / 2).mean() * 100]

    sh, hi = Y < np.percentile(Y, 20), Y > np.percentile(Y, 80)
    rows.append({"black p1": np.percentile(Y, 1), "median": np.percentile(Y, 50), "white p99": np.percentile(Y, 99),
                 "mean": Y.mean(), "%>98": (Y > 0.98).mean() * 100, "sat": sat.mean(),
                 "shadow R-B": bal(sh)[0], "shadow G": bal(sh)[1],
                 "mid R-B": bal(~sh & ~hi)[0], "mid G": bal(~sh & ~hi)[1],
                 "hi R-B": bal(hi)[0], "hi G": bal(hi)[1]})

for key in rows[0]:
    vals = [r[key] for r in rows]
    lo, hi_ = np.nanpercentile(vals, [10, 90])
    print(f"{key:11} median {np.nanmedian(vals):7.3f}   p10..p90 {lo:7.3f} .. {hi_:7.3f}")

if len(sys.argv) > 3:
    cols = 8
    pad = [np.zeros_like(thumbs[0])] * (-len(thumbs) % cols)
    grid = np.vstack([np.hstack(r) for r in np.array_split(np.array(thumbs + pad), len(thumbs + pad) // cols)])
    img = (grid * 255).astype(np.uint8)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                    "-s", f"{img.shape[1]}x{img.shape[0]}", "-i", "-", "-vf", "scale=iw/1.5:-1", sys.argv[3]],
                   input=img.tobytes())
    print("contact sheet ->", sys.argv[3])
