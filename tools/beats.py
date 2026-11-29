"""음악의 비트 펄스(BPM, 위상)를 검출한다. 타임라인 JSON을 주면 컷이 그리드에 얼마나 맞는지도 잰다.

사용: python3 beats.py <음악 파일> [timeline.json]
  timeline.json 은 dump_timeline.py 의 출력이며, 음악은 audio 트랙에서 같은 파일명을 찾아 위치를 읽는다.
주의: 검출되는 펄스는 곡의 실제 박이 아니라 그 배수/분할일 수 있다 (Dreamin: 펄스 166.9 BPM, 컷 단위 = 펄스 x3).
"""
import json
import os
import subprocess
import sys

import numpy as np

SR, N, HOP = 22050, 2048, 256
music = sys.argv[1]
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", music, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
dur = len(x) / SR

# 온셋 강도: 로그 스펙트럼의 양의 변화량 합
frames = (len(x) - N) // HOP
idx = np.arange(N)[None, :] + HOP * np.arange(frames)[:, None]
spec = np.log1p(100 * np.abs(np.fft.rfft(x[idx] * np.hanning(N), axis=1)))
flux = np.r_[0, np.maximum(np.diff(spec, axis=0), 0).sum(1)]
flux = np.maximum(flux - np.convolve(flux, np.ones(16) / 16, "same"), 0)
fr = SR / HOP

# 자기상관으로 대략적인 템포(50~200 BPM), 그다음 BPM·위상 격자 탐색
ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
lags = np.arange(len(ac)) / fr
ok = np.where((lags > 60 / 200) & (lags < 60 / 50))[0]
rough = 60 / lags[ok[np.argmax(ac[ok])]]
best = (-1, 0, 0)
for bpm in np.arange(rough - 2, rough + 2, 0.01):
    p = 60 / bpm
    for ph in np.arange(0, p, 0.01):
        t = np.arange(ph, dur, p)
        s = flux[np.clip((t * fr).astype(int), 0, len(flux) - 1)].mean()
        if s > best[0]:
            best = (s, bpm, ph)
_, bpm, phase = best
period = 60 / bpm
print(f"music {dur:.2f}s  pulse {bpm:.2f} BPM ({period:.4f}s)  first pulse {phase:.3f}s")

if len(sys.argv) > 2:
    tl = json.load(open(sys.argv[2]))
    fps = float(tl["fps"])
    base = os.path.basename(music)
    clip = next(a for tr in tl["audio"].values() for a in tr if a["name"] == base)
    if clip["srcStart"]:
        print(f"경고: 음악이 파일 처음부터 시작하지 않음(srcStart={clip['srcStart']}). 위상 계산이 틀릴 수 있음")
    m0 = clip["start"] / fps  # 타임라인에서 음악 0초의 위치
    v = tl["video"]["1"]
    cuts = [c["start"] / fps for c in v[1:]]
    pos = [((c - m0) - phase) / period for c in cuts if clip["start"] / fps <= c <= clip["end"] / fps]
    k = np.round(pos).astype(int)
    err = (np.array(pos) - k) * period * 1000
    gaps = np.diff(k)
    unit = np.gcd.reduce(gaps[gaps > 0]) if len(gaps) else 0
    print(f"music at TL {m0:.2f}s  cuts in music {len(k)}  median offset {np.median(err):.0f} ms  "
          f"spread(p10..p90) {np.percentile(err, 10):.0f}..{np.percentile(err, 90):.0f} ms")
    print(f"cut spacing in pulses: common unit = {unit} pulse(s) = {unit * period:.3f}s; "
          f"lengths in units: {np.bincount(gaps // max(unit, 1)).tolist()}")
