"""음악에서 타격음(드럼 히트 등 강한 온셋) 위치를 찾는다. HJK Style (docs/style.md 2.3) '컷 지점' 규칙용.

사용: python3 accents.py <음악 파일> <out.json>
출력: {"duration", "accents": [[초, 세기(0~1)], ...]}
방법:
  - 저역(킥, 40~150Hz)과 중고역(스네어·하이햇, 1.5~8kHz)의 로그 스펙트럼 양의 변화량(spectral flux)을 따로 구해 정규화 후 더한다.
  - 0.06초 안의 지역 최대값 중, 주변 4초 평균 + 표준편차보다 큰 것만 남긴다.
  - 세기는 곡 전체 상위 1% 값을 1로 맞춘다.
"""
import json
import subprocess
import sys

import numpy as np

SR, N, HOP = 22050, 1024, 128
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)
fr = SR / HOP
frames = (len(x) - N) // HOP
idx = np.arange(N)[None, :] + HOP * np.arange(frames)[:, None]
spec = np.log1p(100 * np.abs(np.fft.rfft(x[idx] * np.hanning(N), axis=1)))
freq = np.fft.rfftfreq(N, 1 / SR)


def flux(lo, hi):
    b = (freq >= lo) & (freq < hi)
    f = np.r_[0, np.maximum(np.diff(spec[:, b], axis=0), 0).sum(1)]
    return f / (np.percentile(f, 99) + 1e-9)


env = flux(40, 150) + flux(1500, 8000)
win = int(4 * fr)
k = np.ones(win) / win
mean = np.convolve(env, k, "same")
std = np.sqrt(np.maximum(np.convolve(env ** 2, k, "same") - mean ** 2, 0))
half = int(0.03 * fr)
peaks = [i for i in range(half, len(env) - half)
         if env[i] == env[i - half:i + half + 1].max() and env[i] > mean[i] + std[i]]
top = np.percentile(env[peaks], 99) if peaks else 1
acc = [[round(i / fr, 3), round(float(min(env[i] / top, 1)), 3)] for i in peaks]
json.dump({"duration": round(len(x) / SR, 3), "accents": acc}, open(sys.argv[2], "w"))
print(f"{len(acc)} accents in {len(x) / SR:.1f}s; strong(>=0.5) {sum(a[1] >= 0.5 for a in acc)}")
