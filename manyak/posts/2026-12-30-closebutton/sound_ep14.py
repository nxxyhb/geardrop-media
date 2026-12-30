import os
# EP14 sound (닫힘 버튼 되감기): numpy pizzicato BGM + SFX + narration mix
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
def chirp(t, f=2600, amp=0.07): sweep(t, f, f * 1.4, 0.08, amp); sweep(t + 0.11, f * 1.1, f * 1.5, 0.07, amp * 0.85)
def sigh(t, dur=0.7, amp=0.35):
    n = int(SR * dur); y = lowpass(noise(n, 501), 0.06) * 4
    e = np.sin(np.linspace(0, np.pi, n)) ** 0.6 * np.linspace(1, 0.4, n); add(sfx, y * e * amp, t)
def tick(t, amp=0.12, f=3200):
    n = int(SR * 0.025); x = noise(n, int(t * 997)); y = x - lowpass(x, 0.5)
    add(sfx, (y * 0.6 + np.sin(2*np.pi*f*np.arange(n)/SR)) * env_exp(n, 0.005) * amp, t)
def spin(t, dur=0.3, n=10, amp=0.1):   # 시곗바늘 휙: 빨라지는 틱
    for k in range(n): tick(t + dur * (k / n) ** 0.7, amp * (1 - 0.5 * k / n), 2600 + 80 * k)
def swoosh(t, big=False):
    whoosh(t - 0.12, 0.3, 0.32 if big else 0.22, up=True, seed=int(t * 10)); sweep(t - 0.05, 500, 1800, 0.18, 0.08)
    spin(t, 0.3, 12, 0.14)
    if big: boom(t, 0.55, 70, 0.5, 0.8); tone(t + 0.05, 523, 0.6, 0.08, 0.25)
def bell(t0, t1, amp=0.22):
    n = int(SR * (t1 - t0)); tt = np.arange(n) / SR
    am = (np.sin(2*np.pi*24*tt) > 0).astype(np.float32) * 0.6 + 0.4
    s = (np.sin(2*np.pi*2350*tt) + 0.6*np.sin(2*np.pi*3140*tt) + 0.4*np.sin(2*np.pi*4710*tt) + 0.5*np.sin(2*np.pi*1580*tt)) * am
    e = np.ones(n); a = int(SR * 0.02); e[:a] = np.linspace(0, 1, a); e[-a:] = np.linspace(1, 0, a)
    add(hero, s * e * amp, t0)

def yawn(t, dur=0.7, amp=0.4):   # '아흠': 내려가는 모음 + 숨
    n = int(SR * dur); tt = np.arange(n) / SR
    f = 330 * (0.55 ** (tt / dur)); ph = 2*np.pi*np.cumsum(f) / SR
    v = (np.sin(ph) + 0.5*np.sin(2*ph) + 0.25*np.sin(3*ph)) * np.sin(np.linspace(0, np.pi, n)) ** 0.7
    br = lowpass(noise(n, 909), 0.08) * 3 * np.linspace(0.2, 1, n) * np.sin(np.linspace(0, np.pi, n))
    add(hero, (v * 0.8 + br * 0.5) * amp, t)

def click(t, amp=0.18):   # 버튼 '딸깍'
    tick(t, amp, 2400); boom(t, amp * 0.5, 300, 0.06, 0.3)
def rewind(t, dur=0.2):   # 되감기 '삐리릭' + 역재생 휙
    whoosh(t - 0.02, dur + 0.05, 0.28, up=False, seed=int(t * 13))
    for k in range(5): sweep(t + k * dur / 5, 2600 - k * 250, 1400 - k * 150, dur / 5 * 0.9, 0.07)
    spin(t, dur, 10, 0.12)
def door(t0, t1, amp=0.1):   # 문 미끄러지는 소리
    n = int(SR * (t1 - t0)); y = lowpass(noise(n, int(t0 * 77)), 0.015) * 5
    e = np.ones(n); a = min(n // 4, int(SR * 0.08)); e[:a] = np.linspace(0, 1, a); e[-a:] = np.linspace(1, 0, a)
    add(sfx, y * e * amp, t0)
def steps(t0, t1, rate=7.0, amp=0.1):
    k = 0
    while t0 + k / rate < t1: tick(t0 + k / rate, amp, 900 + 200 * (k % 2)); boom(t0 + k / rate, amp * 0.4, 180, 0.05, 0.4); k += 1
def ding(t, amp=0.16):
    tone(t, 1319, 0.9, amp, 0.35); tone(t, 1976, 0.7, amp * 0.35, 0.25)
section(0.0, 0.8, 120, 0.6, -5)
section(1.0, 3.2, 120)
section(3.4, 5.6, 120, 1.0, 2)
section(5.9, 15.7, 150)     # 15.7~16.6 반전 직전 정적 0.9초
section(16.6, 18.1, 150, 0.45, 2)
section(18.1, 19.9, 120, 0.7)
sfx = np.zeros(N, np.float32); hero = np.zeros(N, np.float32)
tone(0.02, 98, 0.8, 0.12, 0.5)                                            # 0.0 긴장
for k in range(3): click(0.02 + k / 3.2 + 0.04, 0.2)                      # 연타 딸깍
sweep(0.3, 700, 420, 0.15, 0.06)                                          # 0.3 이 앙다묾
for a, b in [(0.8, 1.0), (3.2, 3.4), (5.6, 5.9)]: rewind(a, b - a)        # 되감기 3번
click(1.55, 0.2); door(2.0, 3.2, 0.12)                                    # 1.5 꾹 → 문 닫힘
steps(2.1, 3.2, 7.5, 0.09)                                                # 2.1 아주머니 달려옴
_s = sfx; sfx = hero; pop(2.1, 0.12, 1100); sfx = _s                      # 첫 사건 강조
click(3.45, 0.2); door(3.65, 5.6, 0.1)
steps(3.4, 4.1, 7.5, 0.08)
pop(4.1, 0.14, 1500)                                                      # 눈 마주침
steps(4.5, 5.6, 8.0, 0.06)                                                # 배달 기사
sweep(4.9, 600, 420, 0.2, 0.05)                                           # 꾸벅
_s = sfx; sfx = hero; boom(5.9, 0.85, 70, 0.5, 0.9); sfx = _s              # 5.9 이웃 3명 일렬
pop(6.9, 0.15, 1600); tone(7.0, 2400, 0.25, 0.04, 0.08)                   # 놀람 + 식은땀
sweep(7.9, 500, 380, 0.3, 0.05)                                           # 손 가져감
sweep(9.9, 900, 450, 0.25, 0.08)                                          # 이웃 눈 가늘어짐
sweep(11.7, 600, 250, 0.4, 0.07)                                          # 어깨 처짐
click(12.4, 0.22); door(12.45, 13.0, 0.08)                                # 열림
_s = sfx; sfx = hero
for k, mn in enumerate([79, 84, 88]): tone(13.0 + k * 0.06, NOTE(mn), 0.4, 0.1, 0.18)   # 이웃 표정 환해짐
sfx = _s
for a in (13.2, 13.7, 14.2): steps(a, a + 0.6, 5.0, 0.06)                 # 탑승
sweep(14.6, 400, 900, 0.5, 0.05)                                          # 손 근질 (video #2: 14.6로 당김)
pop(15.7, 0.1, 1800)                                                      # 이웃 시선
sweep(16.1, 700, 400, 0.3, 0.05)                                          # 손 내림
_s = sfx; sfx = hero; door(16.6, 17.02, 0.8); boom(17.02, 0.6, 140, 0.3, 0.8); sweep(16.62, 1200, 500, 0.4, 0.12); sfx = _s   # 16.6 문 스르륵 닫힘
pop(16.62, 0.2, 1300); pop(16.68, 0.12, 1900)                             # P 팝
_s = sfx; sfx = hero; ding(17.1, 0.34); ding(17.6, 0.4); sfx = _s        # 층 2 → 3 '띵'
boom(18.1, 0.25, 140, 0.25, 0.6)
tone(18.32, 1568, 1.2, 0.26, 0.45); tone(18.32, 2093, 1.0, 0.1, 0.35)      # 엔딩 띵
pop(18.7, 0.1, 900); sigh(19.3, 0.5, 0.45)                                 # 삐죽, 한숨
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
for a, b in [(0.8, 1.0), (3.2, 3.4), (5.6, 5.9)]: gate(bgm, a, b, 0.04)
SEG = json.loads(sys.argv[1])
vo = np.zeros(N, np.float32); duck = np.ones(N, np.float32)
for p, st in SEG:
    g = 1.5 if os.path.basename(p) in ('s1.wav', 's5.wav') else 1.0   # video #2: s1·s5 +3.5dB(믹스 정규화 뒤 실측 약 +2~3dB)
    a = load(p) * 0.92 * g; add(vo, a, st)
    i0 = int((st - 0.08) * SR); i1 = int((st + len(a) / SR + 0.1) * SR)
    duck[max(0, i0):i1] = 0.3
k = int(SR * 0.06); duck = np.convolve(duck, np.ones(k) / k, mode='same').astype(np.float32)
bgm *= duck
sfx *= 1 - (1 - duck) / 0.7 * 0.5
hero *= 1 - (1 - duck) / 0.7 * 0.3
room = lowpass(noise(N, 77), 0.02) * 6
re = np.zeros(N, np.float32); i0 = int(18.7 * SR); re[i0:] = np.minimum(1, np.arange(N - i0) / (SR * 0.3))
room *= re * 0.05
for k, mn in enumerate([72, 76, 79]): add(bgm, pluck(NOTE(mn), 0.9, 0.07, 0.35), 19.35 + k * 0.12)
mix = vo * 1.0 + bgm * 0.75 + sfx * 0.7 + hero * 0.75 + room
mix /= np.percentile(np.abs(mix), 99.97) / 0.8   # video #2: 드문 피크(19.57 s5+한숨)만 소프트 리미트
mix = 0.89 * np.tanh(mix / 0.89)
fo = int(SR * 0.2); mix[-fo:] *= np.linspace(1, 0, fo) ** 1.5   # video #2: 19.7초부터 0.2초 페이드
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
