# EP08 sound (집 가고 싶다 하면 집이 회사로 온다면): numpy pizzicato BGM + SFX + narration mix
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
section(1.0, 6.0, 120)
section(6.0, 15.5, 150)             # 집이 들어온 뒤 가속
# 15.5-16.4 반전 직전 정적 0.9초
section(16.4, 18.4, 120, 0.8, 3)    # 반전(재택)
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
whoosh(0.78, 0.24, 0.25, up=False, seed=11); sweep(0.8, 1600, 200, 0.2, 0.08)      # 되감기
rumble(0.0, 0.8, 0.35, 41); whoosh(0.0, 0.7, 0.2, seed=12)                          # 콜드오픈 날아오는 집·서류
for k in range(3): pop(1.25 + k * 0.18, 0.06, 260)                                  # 엎어지며 중얼
boom(2.0, 0.85, 45, 1.0, 2.6); rumble(2.0, 1.2, 0.55, 42)                           # 쿠구궁(첫 사건)
whoosh(3.35, 0.5, 0.35, seed=13); whoosh(3.9, 0.6, 0.25, seed=14)                   # 도시 상공
rumble(4.6, 1.3, 0.3, 43); pop(5.2, 0.3, 380)                                       # 창 가득 지붕·벌떡
boom(6.0, 0.7, 55, 0.6, 2.0)                                                         # 벽이 블록처럼
for k in range(5): pop(6.08 + k * 0.09, 0.22, 520 + k * 90)
whoosh(6.15, 0.6, 0.3, seed=15)                                                       # 방이 미끄러져 옴
boom(7.0, 0.45, 70, 0.4, 1.2); pop(7.05, 0.2, 300)                                  # 침대가 책상 밀고 도착
whoosh(7.8, 0.35, 0.3, seed=16); sweep(8.3, 300, 900, 0.25, 0.12); pop(8.35, 0.25, 350)   # 점프·풀썩
for gt in [7.8, 8.8]: tone(gt + 0.02, 1568, 0.3, 0.13, 0.1); tone(gt + 0.1, 2093, 0.3, 0.1, 0.1)   # 게이지 +1
whoosh(8.8, 0.3, 0.15, seed=17)                                                       # 이불 끌어올림
pop(10.0, 0.25, 700); tone(10.05, 220, 0.6, 0.05, 0.4)                              # 냉장고
boom(10.8, 0.35, 80, 0.35, 1.0)                                                       # 소파 털썩
for gt in [9.8, 11.8]: sweep(gt, 900, 500, 0.25, 0.07)                              # 게이지 -1
sweep(12.8, 600, 300, 0.3, 0.1)                                                      # 이불 슬쩍
for k, f in enumerate([784, 659, 523]): tone(13.82 + k * 0.32, f, 0.6, 0.16, 0.3)  # 6시 땡땡땡
for k in range(10): pop(13.9 + k * 0.16, 0.08, 300 + (k % 2) * 60)                  # 퇴장 발소리
whoosh(14.2, 0.35, 0.15, seed=18)                                                     # 이불 걷기
whoosh(15.35, 0.3, 0.3, seed=19); boom(15.6, 0.35, 75, 0.35, 1.0)                   # 던지고 풀썩
tone(15.4, 1568, 0.3, 0.12, 0.1); tone(15.48, 2093, 0.3, 0.1, 0.1)
sweep(16.15, 220, 160, 0.3, 0.12); pop(16.35, 0.25, 260)                            # 화면 밖 문 끼익·딸깍
boom(16.4, 0.4, 50, 0.5, 1.0)                                                         # 반전 컷
pop(17.0, 0.35, 1200); tone(17.0, 523, 0.8, 0.18, 0.3); tone(17.0, 622, 0.8, 0.14, 0.3)   # 팝 '재택'
tone(18.4, 1568, 1.2, 0.3, 0.45); tone(18.4, 2093, 1.0, 0.12, 0.35)                 # 엔딩 띵
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
gate(bgm, 0.8, 1.0, 0.04)
gate(bgm, 15.5, 16.4, 0.12)
# 정적 구간 완전 무음 방지: 아주 작은 룸톤 + 낮은 패드(video#1 메모)
i0, i1 = int(15.45*SR), int(16.45*SR); n = i1 - i0
rt = lowpass(noise(n, 77), 0.05) * 0.06 + np.sin(2*np.pi*110*np.arange(n)/SR) * 0.025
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
