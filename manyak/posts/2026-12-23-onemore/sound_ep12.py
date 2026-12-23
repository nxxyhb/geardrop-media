# EP12 sound (릴스 하나에 2시간씩): numpy pizzicato BGM + SFX + narration mix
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
# 15.85-16.8 반전 직전 정적 0.95초 (띠링·딩동만)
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
section(0.0, 0.8, 120, 0.6, -5)
section(1.0, 5.9, 120)
section(5.9, 14.45, 150)   # video #2: 14.5~15.5 BGM 정적(초침 똑딱만) → 15.5 첫 벨
section(16.8, 18.0, 150, 0.5, 2)
section(18.0, 19.9, 120, 0.7)
sfx = np.zeros(N, np.float32); hero = np.zeros(N, np.float32)
pop(0.02, 0.18, 1300); sweep(0.3, 600, 1400, 0.15, 0.06)                  # 0.0 놀람, 0.3 눈동자
whoosh(0.78, 0.22, 0.25, up=False, seed=11); sweep(0.8, 1600, 200, 0.2, 0.08)   # 되감기
pop(1.92, 0.08, 2200)                                                      # 엄지 톡
for s_, b_ in [(2.4, False), (3.9, False), (5.9, True), (10.6, True), (18.5, False)]: swoosh(s_, b_)
pop(2.8, 0.12, 700); pop(2.9, 0.08, 900)                                   # 풉
for k in range(4): pop(4.3 + k * 0.11, 0.06, 1100 + 80 * k)               # 킥킥
sweep(5.3, 400, 1500, 0.2, 0.1)                                            # 올려다보며 놀람
boom(8.9, 0.25, 110, 0.25, 0.5)                                            # 폰 가슴 위 툭
sweep(9.4, 300, 600, 0.3, 0.05)                                            # 천장 응시
for k, mn in enumerate([84, 88, 91, 96]): tone(10.75 + k * 0.09, NOTE(mn), 0.5, 0.06, 0.2)   # 해돋이 반짝
chirp(12.45, 2600, 0.09); chirp(13.3, 2900, 0.07)                           # 새 짹
tick(14.4, 0.35, 1800); pop(14.41, 0.1, 500)                               # 전원 '틱'
boom(14.85, 0.2, 140, 0.2, 0.4)                                            # 탁자에 톡
for k in range(4): tick(14.55 + k * 0.25, 0.3 if k % 2 == 0 else 0.24, 2400 if k % 2 == 0 else 1900)   # 14.5~15.5 초침 똑…딱…(정적 속)
for k in range(16): tick(15.5 + k * 0.05, 0.12, 3000)                      # 초침 두 바퀴 똑딱똑딱
chirp(15.6, 2700, 0.08)                                                    # 새 짹
_s = sfx; sfx = hero; boom(15.5, 0.35, 300, 0.25, 0.6); tone(15.5, 2350, 0.5, 0.35, 0.2); sfx = _s   # 15.5 첫 벨 '땡'
bell(15.52, 18.0, 0.42)                                                    # 따르르릉 (시계) — video #2: 크게
pop(16.32, 0.2, 1500)                                                      # 눈 번쩍
pop(17.2, 0.16, 1800)                                                      # 눈 동그래짐
sigh(17.5, 0.5, 0.45)                                                      # 하…
_s = sfx; sfx = hero; boom(18.0, 0.6, 160, 0.18, 1.5); pop(18.0, 0.4, 700); sfx = _s   # 손바닥 '탁'
tone(18.42, 1568, 1.2, 0.26, 0.45); tone(18.42, 2093, 1.0, 0.1, 0.35)      # 엔딩 띵
pop(18.9, 0.14, 1600)                                                      # 놀람
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
gate(bgm, 0.8, 1.0, 0.04)
SEG = json.loads(sys.argv[1])
vo = np.zeros(N, np.float32); duck = np.ones(N, np.float32)
for p, st in SEG:
    a = load(p) * 0.92; add(vo, a, st)
    i0 = int((st - 0.08) * SR); i1 = int((st + len(a) / SR + 0.1) * SR)
    duck[max(0, i0):i1] = 0.3
k = int(SR * 0.06); duck = np.convolve(duck, np.ones(k) / k, mode='same').astype(np.float32)
bgm *= duck
sfx *= 1 - (1 - duck) / 0.7 * 0.5
hero *= 1 - (1 - duck) / 0.7 * 0.45
# 19.0~19.9 룸톤 꼬리(방 공기 + 아주 작은 피치카토 여운) — video #1 하드컷 수정
room = lowpass(noise(N, 77), 0.02) * 6
re = np.zeros(N, np.float32); i0 = int(18.7 * SR); re[i0:] = np.minimum(1, np.arange(N - i0) / (SR * 0.3))
room *= re * 0.05
for k, mn in enumerate([72, 76, 79]): add(bgm, pluck(NOTE(mn), 0.9, 0.07, 0.35), 19.35 + k * 0.12)
mix = vo * 1.0 + bgm * 0.75 + sfx * 0.7 + hero * 0.6 + room
mix /= np.abs(mix).max() / 0.89
fo = int(SR * 0.3); mix[-fo:] *= np.linspace(1, 0, fo) ** 1.5   # 마지막 0.3초 페이드
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
