# EP10 sound (아무거나 하면 진짜 아무거나 나온다면): numpy pizzicato BGM + SFX + narration mix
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
section(0.0, 1.2, 120)
section(1.45, 6.2, 120)
section(6.2, 16.0, 150)             # 냉장고 착지(6.2) 이후 가속
# 16.0-16.9 반전 직전 정적 0.9초
section(16.9, 18.4, 120, 0.8, 3)    # 반전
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

def gulp(t): sweep(t, 420, 120, 0.25, 0.35); boom(t + 0.05, 0.5, 70, 0.35, 0.6)
def bbok(t, amp=0.3): sweep(t, 300, 900, 0.09, amp); pop(t + 0.06, amp * 0.6, 700)   # 볼 '뽁'
def bonk(t): tone(t, 880, 0.5, 0.2, 0.12); tone(t, 1320, 0.4, 0.1, 0.1); thud(t, 0.3)    # 전등 '통'
def crack(t, amp=0.4, seed=90):
    for k in range(6):
        n = int(SR * 0.05); x = noise(n, seed + k); y = x - lowpass(x, 0.4); add(sfx, y * env_exp(n, 0.012) * amp, t + k * 0.035)
def flutter(t0, t1, seed=95):
    r = np.random.default_rng(seed); t = t0
    while t < t1:
        n = int(SR * 0.05); x = noise(n, int(t * 1000)); y = x - lowpass(x, 0.25); add(sfx, y * np.sin(np.linspace(0, np.pi, n)) * 0.06, t); t += 0.06 + r.random() * 0.05

def quack(t, amp=0.3):  # 고무 오리 '꽥'
    for k, (f0, f1) in enumerate([(700, 1100), (1000, 650)]):
        n = int(SR * 0.12); tt = np.arange(n) / SR
        f = f0 * (f1 / f0) ** (tt / 0.12); ph = 2*np.pi*np.cumsum(f) / SR
        s = np.sign(np.sin(ph)) * 0.5 + np.sin(ph) * 0.5
        add(sfx, s * np.sin(np.linspace(0, np.pi, n)) * amp, t + k * 0.11)
def twinkle(t):  # 회전목마 오르골
    for k, mnote in enumerate([84, 88, 91, 96, 91, 88]): tone(t + k * 0.12, NOTE(mnote), 0.5, 0.09, 0.2)
rumble(0.0, 1.2, 0.25, 41)                                                         # 콜드 오픈
whoosh(1.18, 0.27, 0.25, up=False, seed=11); sweep(1.2, 1600, 200, 0.25, 0.08)     # 되감기 1.2~1.45
pop(1.75, 0.18, 300); thud(1.85, 0.15)                                              # 메뉴판 덮기
sweep(2.1, 1800, 500, 0.3, 0.1)                                                      # 수박 낙하
# 수박 '통!' — 내레이션 덕킹을 받지 않는 별도 버스(big)로, 착지음이 또렷하게 (피크 -4~-6dB 목표)
big = np.zeros(N, np.float32)
def knock(t, f, dur, amp, tau):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*2.7*tt)) * env_exp(n, tau); s[:40] *= np.linspace(0, 1, 40)
    i = int(t * SR); big[i:i+n] += (s * amp)[:max(0, min(n, N - i))]
knock(2.4, 150, 0.45, 0.9, 0.09); knock(2.4, 320, 0.2, 0.35, 0.04)
nz = lowpass(noise(int(SR*0.3), 5), 0.08) * env_exp(int(SR*0.3), 0.05) * 3.0; big[int(2.4*SR):int(2.4*SR)+len(nz)] += nz
knock(2.58, 170, 0.25, 0.3, 0.06)                                                     # 작은 바운스
whoosh(3.38, 0.2, 0.12, seed=14)
whoosh(4.4, 0.25, 0.08, seed=15); whoosh(4.7, 0.2, 0.06, seed=16)                    # 고개 젓기
sweep(5.92, 1400, 300, 0.28, 0.1); boom(6.2, 0.95, 50, 0.9, 2.2); pop(6.22, 0.35, 180)   # 냉장고 낙하·'쿵'
for k in range(3): pop(7.0 + k * 0.12, 0.07, 1400 + k * 200)                        # 냉장고 문 달그락
whoosh(8.63, 0.2, 0.1, seed=17)
sweep(9.65, 1200, 300, 0.35, 0.1); boom(10.0, 0.7, 70, 0.6, 1.4); quack(10.15, 0.28)  # 오리 낙하·착지·'꽥'
whoosh(10.9, 0.25, 0.08, seed=18)                                                    # 고개 젓기
whoosh(11.58, 0.25, 0.15, seed=19)
sweep(11.65, 2200, 300, 0.35, 0.14)                                                  # 회전목마 낙하
boom(12.0, 1.0, 45, 1.0, 2.6); rumble(12.0, 0.8, 0.35, 44); twinkle(12.2)            # 회전목마 '쾅' + 오르골
whoosh(13.83, 0.2, 0.1, seed=21)
whoosh(16.68, 0.2, 0.1, seed=22)
whoosh(16.9, 0.45, 0.2, seed=23); pop(17.3, 0.3, 1200); tone(16.95, 523, 0.8, 0.16, 0.3); tone(16.95, 659, 0.8, 0.12, 0.3)   # 반전: 접시 스르륵 + 팝
tone(18.4, 1568, 1.2, 0.28, 0.45); tone(18.4, 2093, 1.0, 0.1, 0.35)                 # 엔딩 띵
hero = np.zeros(N, np.float32)
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
gate(bgm, 1.2, 1.45, 0.04)
gate(bgm, 16.0, 16.9, 0.12)
i0, i1 = int(15.95*SR), int(16.92*SR); n = i1 - i0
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
sduck = 1 - (1 - duck) / 0.7 * 0.55   # 내레이션 구간 효과음 약하게
sfx *= sduck
mix = vo * 1.0 + bgm * 0.8 + sfx * 0.6 + hero * 0.75 + big * 0.27
mix /= np.abs(mix).max() / 0.89
fo = int(SR * 0.5); mix[-fo:] *= np.linspace(1, 0, fo)
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
