# EP13 sound (폰이 나를 읽씹): numpy pizzicato BGM + SFX + narration mix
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
section(0.0, 0.8, 120, 0.6, -5)
section(1.0, 5.9, 120)
section(5.9, 15.7, 150)     # 15.7~16.6 반전 직전 정적 0.9초
section(16.6, 18.1, 150, 0.45, 2)
section(18.1, 19.9, 120, 0.7)
sfx = np.zeros(N, np.float32); hero = np.zeros(N, np.float32)
tone(0.02, 98, 0.8, 0.12, 0.5); pop(0.02, 0.12, 700)                      # 0.0 긴장
sweep(0.3, 700, 400, 0.15, 0.07)                                          # 0.3 찡그림
whoosh(0.78, 0.22, 0.25, up=False, seed=11); sweep(0.8, 1600, 200, 0.2, 0.08)   # 되감기
boom(1.72, 0.22, 160, 0.2, 0.6); pop(1.72, 0.16, 900)                     # 폰 테이블에 '톡'
_s = sfx; sfx = hero
for k, mn in enumerate([84, 88, 91]): tone(2.1 + k * 0.06, NOTE(mn), 0.4, 0.12, 0.18)   # 2.1 눈 반짝
sfx = _s
sweep(2.6, 900, 450, 0.18, 0.09)                                          # 째림
pop(3.9, 0.06, 1200)                                                      # 손 뻗음
whoosh(4.2, 0.25, 0.3, up=True, seed=21); sweep(4.28, 500, 1700, 0.15, 0.08)    # 4.3 휙 피함
pop(4.9, 0.14, 1500)                                                      # 멈춤
_s = sfx; sfx = hero; boom(5.9, 0.5, 70, 0.5, 0.8); sfx = _s              # 5.9 기기 한꺼번에 등 돌림
for k in range(3): whoosh(5.85 + k * 0.05, 0.4, 0.2, up=False, seed=31 + k)
pop(7.3, 0.15, 1600)                                                      # 7.3 놀람(video #2: 반응 컷)
sweep(8.1, 600, 350, 0.25, 0.06)                                          # 8.1 숙임
sweep(10.95, 400, 1300, 0.3, 0.09)                                        # 눈 굴림
_s = sfx; sfx = hero; tone(11.4, 1568, 0.5, 0.42, 0.22); tone(11.52, 2093, 0.6, 0.38, 0.25); sfx = _s   # 11.4 '띠링'(읽음)
whoosh(12.35, 0.4, 0.22, up=True, seed=41)                                # 소파에서 내려옴
boom(13.0, 0.35, 120, 0.3, 0.8)                                           # 무릎 '쿵'
pop(13.55, 0.1, 600); pop(13.58, 0.08, 800)                               # 합장
sweep(14.8, 500, 300, 0.25, 0.05)                                         # 고개 숙임
pop(15.6, 0.08, 1800)                                                     # 힐끗
_s = sfx; sfx = hero; sweep(15.95, 600, 2400, 0.45, 0.22)
for k, mn in enumerate([79, 84, 88, 91]): tone(16.0 + k * 0.07, NOTE(mn), 0.5, 0.14, 0.2)   # 16.0 화면 밝아짐
sfx = _s
whoosh(16.5, 0.15, 0.15, up=True, seed=51)                                # 반전 컷
pop(16.62, 0.2, 1300); pop(16.68, 0.12, 1900)                             # 16.6 P 팝(video #2 권고)
yawn(17.1, 0.75, 0.55)                                                    # '아흠'
sweep(17.5, 900, 200, 0.4, 0.06)                                          # 화면 꺼짐
boom(18.1, 0.25, 140, 0.25, 0.6)
tone(18.32, 1568, 1.2, 0.26, 0.45); tone(18.32, 2093, 1.0, 0.1, 0.35)      # 엔딩 띵
pop(18.7, 0.1, 900); sigh(19.3, 0.55, 0.45)                                # 삐죽, 한숨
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
hero *= 1 - (1 - duck) / 0.7 * 0.3
room = lowpass(noise(N, 77), 0.02) * 6
re = np.zeros(N, np.float32); i0 = int(18.7 * SR); re[i0:] = np.minimum(1, np.arange(N - i0) / (SR * 0.3))
room *= re * 0.05
for k, mn in enumerate([72, 76, 79]): add(bgm, pluck(NOTE(mn), 0.9, 0.07, 0.35), 19.35 + k * 0.12)
mix = vo * 1.0 + bgm * 0.75 + sfx * 0.7 + hero * 0.75 + room
mix /= np.abs(mix).max() / 0.89
fo = int(SR * 0.3); mix[-fo:] *= np.linspace(1, 0, fo) ** 1.5
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
