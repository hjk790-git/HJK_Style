"""원본 클립의 카메라 움직임을 측정해 고정/역동을 판정하고, 흔들림이 가장 적은 구간(In/Out)을 찾는다.

사용: python3 stability.py <길이(초)> <클립> [<클립> ...] [--json out.json]
  길이: 쓰려는 샷 길이(초). 비트 그리드에서 정한 값을 넣는다.
출력(클립마다): 판정(static/dynamic/review), 움직임 수치, 추천 In/Out(초).
  - static: 앞뒤 최소 여백을 두고, 흔들림이 가장 적은 구간 중 클립 중앙에 가까운 곳을 고른다 (docs/style.md 2.4).
  - dynamic: 카메라가 크게 움직이는 클립. 추천 구간은 참고용이며 In/Out은 문맥에 따라 정한다.
  - review: 완만한 핸드헬드 ~ 움직임이 있는 장면이 섞인 구간. 썸네일을 보고 판단하거나 사용자에게 확인한다.
방법: 저해상도 흑백 프레임 사이의 위상 상관(phase correlation)으로 화면 전체의 이동량을 구한다.
  이동량을 1초 이동평균한 값 = 의도된 카메라 이동(팬/워킹), 나머지 = 흔들림.
한계 (Dreamin 52클립 보정 결과):
  - 피사체 움직임(사람, 헤드라이트)은 판정하지 못한다. 삼각대로 찍은 역동적 장면도 static 으로 나온다.
  - 프레임 차이로 피사체 움직임을 재 보았으나 핸드헬드 흔들림과 구분되지 않아 쓰지 않는다.
"""
import json
import subprocess
import sys

import numpy as np

FPS, W = 12, 320              # 분석용 프레임레이트, 가로 해상도
HEAD_MIN, TAIL_MIN = 1.0, 1.0  # Dreamin 실측: 앞뒤를 자를 때 최소 약 1초
PEAK_MIN = 0.15                    # 위상 상관 피크가 이보다 약하면 이동량 측정을 믿지 않음
# 의도된 카메라 이동 p75 (화면 폭 %/초). Dreamin 52클립: 삼각대급 0~2, 완만한 핸드헬드 3~7, 이동 촬영 8 이상
STATIC_MAX, DYNAMIC_MIN = 2.0, 10.0


def frames(path):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", path], capture_output=True, text=True).stdout.split(",")
    h = round(W * int(probe[1]) / int(probe[0]) / 2) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-i", path,
                          "-vf", f"fps={FPS},scale={W}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, W).astype(np.float32)


def shifts(z):
    """연속 프레임 사이 화면 이동량 (dx, dy) 픽셀. 상관 피크가 약한(신뢰도 낮은) 프레임은 앞뒤 값으로 보간."""
    win = np.outer(np.hanning(z.shape[1]), np.hanning(z.shape[2]))
    F = np.fft.fft2(z * win)
    out, peak = [], []
    for a, b in zip(F[:-1], F[1:]):
        r = a * np.conj(b)
        c = np.abs(np.fft.ifft2(r / (np.abs(r) + 1e-9)))
        y, x = np.unravel_index(np.argmax(c), c.shape)
        out.append((x if x < c.shape[1] // 2 else x - c.shape[1], y if y < c.shape[0] // 2 else y - c.shape[0]))
        peak.append(c.max())
    out, ok = np.array(out, float), np.array(peak) >= PEAK_MIN
    if ok.sum() >= 2:
        t = np.arange(len(out))
        out = np.stack([np.interp(t, t[ok], out[ok, i]) for i in range(2)], 1)
    return out


def analyze(path, length):
    f = frames(path)
    z = (f - f.mean((1, 2), keepdims=True)) / (f.std((1, 2), keepdims=True) + 1e-6)  # 밝기·대비 정규화
    dur = len(f) / FPS
    v = shifts(z) * FPS / W * 100                       # 화면 폭 %/초
    k = np.ones(FPS) / FPS
    pan = np.stack([np.convolve(v[:, i], k, "same") for i in range(2)], 1)
    jitter = np.linalg.norm(v - pan, axis=1)
    pan_speed = np.linalg.norm(pan, axis=1)
    motion = np.percentile(pan_speed, 75)
    kind = "static" if motion < STATIC_MAX else "dynamic" if motion > DYNAMIC_MIN else "review"

    res = {"clip": path, "duration": round(dur, 2), "kind": kind, "pan_p75": round(float(motion), 2),
           "jitter_median": round(float(np.median(jitter)), 2)}
    n = int(round(length * FPS))
    lo, hi = int(HEAD_MIN * FPS), len(v) - int(TAIL_MIN * FPS) - n
    if hi < lo:  # 앞뒤 여백을 둘 수 없을 만큼 짧은 클립
        lo, hi = 0, max(len(v) - n, 0)
    score = np.convolve(jitter + pan_speed, np.ones(n) / n, "valid")[lo:hi + 1]
    if len(score) == 0:
        res["note"] = "클립이 요청 길이보다 짧음"
        return res
    good = np.where(score <= score.min() * 1.1 + 0.05)[0] + lo   # 최소값의 10% 이내 후보
    center = (len(v) - n) / 2
    start = good[np.argmin(np.abs(good - center))]
    res.update({"in": round(start / FPS, 2), "out": round((start + n) / FPS, 2),
                "window_motion": round(float(score[start - lo]), 2), "best_motion": round(float(score.min()), 2)})
    return res


if __name__ == "__main__":
    args = sys.argv[1:]
    out_json = None
    if "--json" in args:
        i = args.index("--json")
        out_json = args[i + 1]
        del args[i:i + 2]
    length, clips = float(args[0]), args[1:]
    results = []
    for c in clips:
        r = analyze(c, length)
        results.append(r)
        print(f"{c.split('/')[-1]:24} {r['duration']:6.1f}s  {r['kind']:10} pan {r['pan_p75']:5.2f}  "
              f"jitter {r['jitter_median']:5.2f}  "
              f"In {r.get('in', '-')}  Out {r.get('out', '-')}  {r.get('note', '')}",
              flush=True)
    if out_json:
        json.dump(results, open(out_json, "w"), ensure_ascii=False, indent=1)
