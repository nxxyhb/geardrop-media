# EP09 sound (내일부터 할 때마다 내일이 안 온다면): numpy pizzicato BGM + SFX + narration mix
import numpy as np, subprocess, sys, json
from scipy.io import wavfile
SR = 44100; DUR = 19.9
N = int(SR * DUR)
def load(p):
    sr, a = wavfile.read(p); a = a.astype(np.float32)
    if a.ndim > 1: a = a.mean(1)
    return a / (np.abs(a).max() + 1e-9)
def env_exp(n, tau): return np.exp(-np.arange(n) / (SR * tau))
def pluck(f, dur=0.35, amp=0.3, tau=0.12):
    n = int(SR * dur); t = np.arange(n) / SR
    s = np.sin(2*np.pi*f*t) + 0.45*np.sin(4*np.pi*f*t) + 0.2*np.sin(6*np.pi*f*t)
    a = env_exp(n, tau); a[:60] *= np.linspace(0, 1, 60)
    return s * a * amp
def add(buf, x, t):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i]
def noise(n, seed=1): return np.random.default_rng(seed).standard_normal(n).astype(np.float32)
def lowpass(x, a=0.1):
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)

bgm = np.zeros(N, np.float32)
prog = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
mel = [72, 76, 79, 76, 74, 72, 69, 72, 74, 77, 76, 74, 72, 71, 72, 67]
def section(t0, t1, bpm, amp=1.0, shift=0):
    beat = 60 / bpm / 2
    t = t0; k = 0
    while t < t1 - 0.01:
        ch = prog[(k // 8) % 4]
        if k % 2 == 0: add(bgm, pluck(NOTE(ch[0] - 12 + shift), 0.5, 0.32 * amp, 0.18), t)
        add(bgm, pluck(NOTE(ch[1 + k % 3] + shift), 0.3, 0.13 * amp, 0.09), t)
        if k % 2 == 0: add(bgm, pluck(NOTE(mel[(k // 2) % 16] + shift), 0.35, 0.16 * amp, 0.11), t)
        t += beat; k += 1
section(0.0, 0.8, 120)
section(1.0, 7.0, 120)
section(7.0, 15.7, 150)             # 폭증 이후 가속
# 15.7-16.6 반전 직전 정적 0.9초
section(16.6, 18.4, 120, 0.8, 3)    # 반전
section(18.4, 19.9, 110, 0.6, 0)    # 엔딩
sfx = np.zeros(N, np.float32)
def boom(t, amp=0.9, f=55, dur=0.7, nz=2.0):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = np.sin(2*np.pi*(f + 60*np.exp(-tt*18))*tt) * env_exp(n, 0.18)
    s += lowpass(noise(n, int(t*100)), 0.03) * env_exp(n, 0.12) * nz
    add(sfx, s * amp, t)
def pop(t, amp=0.35, f=900):
    n = int(SR * 0.09); tt = np.arange(n) / SR
    s = np.sin(2*np.pi*(f + 1400*tt/0.09)*tt) * env_exp(n, 0.025)
    add(sfx, s * amp, t)
def whoosh(t, dur, amp=0.3, up=True, seed=3):
    n = int(SR * dur); x = noise(n, seed)
    a = np.linspace(0.02, 0.35, n) if up else np.linspace(0.35, 0.02, n)
    y = np.zeros(n, np.float32); acc = 0.0
    for i in range(n): acc += a[i] * (x[i] - acc); y[i] = acc
    e = np.sin(np.linspace(0, np.pi, n))
    add(sfx, y * e * amp * 3, t)
def tone(t, f, dur, amp, tau=0.3):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt)) * env_exp(n, tau)
    add(sfx, s * amp, t)
def sweep(t, f0, f1, dur, amp):
    n = int(SR * dur); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / dur); ph = 2*np.pi*np.cumsum(f) / SR
    add(sfx, np.sin(ph) * np.sin(np.linspace(0, np.pi, n)) * amp, t)
def splash(t, amp=0.4, seed=12):
    n = int(SR * 0.6); x = noise(n, seed); y = x - lowpass(x, 0.2)
    add(sfx, y * env_exp(n, 0.15) * amp, t)


def rumble(t, dur, amp=0.4, seed=40):
    n = int(SR * dur); y = lowpass(noise(n, seed), 0.02) * 3
    y *= np.sin(np.linspace(0, np.pi, n)) ** 0.7; add(sfx, y * amp, t)
def cascade(t0, t1, n, amp=0.12, seed=50):   # 책 우르르 툭툭
    r = np.random.default_rng(seed)
    for k in range(n): pop(t0 + (t1 - t0) * r.random(), amp * (0.6 + 0.4 * r.random()), 180 + 260 * r.random())
def thud(t, amp=0.3): boom(t, amp, 90, 0.25, 0.8)
def slam(t): boom(t, 0.95, 48, 0.9, 2.4); pop(t, 0.4, 160); thud(t + 0.02, 0.4)   # 달력 쾅
def chirp(t, f=2600): sweep(t, f, f * 1.4, 0.08, 0.07); sweep(t + 0.11, f * 1.1, f * 1.5, 0.07, 0.06)
rumble(0.0, 0.8, 0.3, 41); cascade(0.0, 0.8, 18, 0.14, 51); thud(0.05, 0.35)       # 콜드 오픈: 옷장 와르르
whoosh(0.78, 0.24, 0.25, up=False, seed=11); sweep(0.8, 1600, 200, 0.2, 0.08)      # 되감기
pop(1.7, 0.18, 900); whoosh(1.72, 0.3, 0.12, seed=13)                               # B1 + 밀기
sweep(1.85, 500, 900, 0.3, 0.06)                                                     # 장 들림
slam(2.2)                                                                             # 첫 사건 쾅
chirp(3.05); chirp(3.4, 2900)                                                         # 아침 새소리
sweep(3.5, 700, 2400, 0.22, 0.1); tone(3.6, 2093, 0.3, 0.08, 0.1); tone(3.68, 2637, 0.3, 0.06, 0.1)   # 휙 지워짐
for k in range(3): thud(4.6 + k * 0.08 + 0.25, 0.28)                                # 3권 툭툭툭
pop(6.0, 0.18, 900); whoosh(6.02, 0.3, 0.12, seed=14); sweep(6.05, 500, 900, 0.3, 0.06)
slam(6.4)
boom(7.0, 0.8, 55, 0.7, 2.2); cascade(7.05, 8.1, 40, 0.13, 52); rumble(7.0, 1.2, 0.35, 43)    # 옷장 폭발
whoosh(8.3, 0.4, 0.2, seed=15); cascade(8.4, 9.1, 30, 0.13, 53)                     # 천장 와르르
boom(9.2, 0.5, 70, 0.5, 1.4); rumble(9.2, 0.6, 0.3, 44)                             # 허리까지 솟음
whoosh(10.05, 0.4, 0.25, seed=16)
pop(10.7, 0.3, 500); boom(10.72, 0.45, 80, 0.4, 1.2); cascade(10.75, 11.9, 30, 0.1, 54)       # 창문 활짝
for k in range(9): thud(12.15 + k * 0.32, 0.16)                                     # 착착
for k in range(16):                                                                  # 연필 사각사각
    n = int(SR * 0.07); x = noise(n, 60 + k); y = x - lowpass(x, 0.3); add(sfx, y * np.sin(np.linspace(0, np.pi, n)) * 0.05, 12.2 + k * 0.18)
for k, f in enumerate([784, 988, 1175]): tone([13.4, 14.3, 15.1][k], f, 0.4, 0.12, 0.15)     # 달력 단계
tone(15.15, 1568, 0.6, 0.12, 0.25)                                                   # 안도
pop(15.7, 0.12, 900)                                                                  # B3
slam(16.6); cascade(16.62, 17.12, 30, 0.16, 55)                                     # 리셋 쾅 + 우르르
pop(17.1, 0.35, 1200); tone(17.1, 523, 0.8, 0.16, 0.3); tone(17.1, 554, 0.8, 0.12, 0.3)      # 팝
for k in range(18): tone(18.45 + k * 0.075, 2400 if k % 2 else 2200, 0.06, 0.05, 0.02)       # 알람 따르릉
tone(18.4, 1568, 1.2, 0.28, 0.45); tone(18.4, 2093, 1.0, 0.1, 0.35)                 # 엔딩 띵
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
gate(bgm, 0.8, 1.0, 0.04)
gate(bgm, 15.7, 16.6, 0.12)
i0, i1 = int(15.65*SR), int(16.62*SR); n = i1 - i0
rt = lowpass(noise(n, 77), 0.05) * 0.05 + np.sin(2*np.pi*110*np.arange(n)/SR) * 0.02
rt *= np.sin(np.linspace(0, np.pi, n)) ** 0.5
bgm[i0:i1] += rt

SEG = json.loads(sys.argv[1])
vo = np.zeros(N, np.float32); duck = np.ones(N, np.float32)
for p, st in SEG:
    a = load(p) * 0.92; add(vo, a, st)
    i0 = int((st - 0.08) * SR); i1 = int((st + len(a) / SR + 0.1) * SR)
    duck[max(0, i0):i1] = 0.3
k = int(SR * 0.06); duck = np.convolve(duck, np.ones(k) / k, mode='same').astype(np.float32)
bgm *= duck
sduck = 1 - (1 - duck) / 0.7 * 0.8   # 내레이션 구간 효과음 0.2배(약 -14dB)
sfx *= sduck
mix = vo * 1.0 + bgm * 0.8 + sfx * 0.6
mix /= np.abs(mix).max() / 0.89
fo = int(SR * 0.5); mix[-fo:] *= np.linspace(1, 0, fo)
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
