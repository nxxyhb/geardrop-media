# EP11 sound (담아만 둔 장바구니 물건들이 방을 점령한다면): numpy pizzicato BGM + SFX + narration mix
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
section(0.0, 0.8, 120, 0.7)
section(1.0, 5.9, 120)
section(5.9, 13.85, 150)            # 카트 폭발(5.9) 이후 가속
section(13.85, 15.85, 150, 0.55, -5) # 새벽(조용히)
# 15.85-16.8 반전 직전 정적 0.95초 (띠링·딩동만)
section(16.8, 18.4, 120, 0.8, 3)    # 반전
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

def tong(t, amp=0.8, f=150): knock(t, f, 0.4, amp, 0.08); knock(t, f * 2.1, 0.18, amp * 0.35, 0.035)
def sigh(t, dur=0.7, amp=0.35):  # '푸우'
    n = int(SR * dur); y = lowpass(noise(n, 501), 0.06) * 4
    e = np.sin(np.linspace(0, np.pi, n)) ** 0.6 * np.linspace(1, 0.4, n); add(sfx, y * e * amp, t)
big = np.zeros(N, np.float32)
def knock(t, f, dur, amp, tau):
    n = int(SR * dur); tt = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*2.7*tt)) * env_exp(n, tau); s[:40] *= np.linspace(0, 1, 40)
    i = int(t * SR); big[i:i+n] += (s * amp)[:max(0, min(n, N - i))]
tong(0.0, 0.35, 260); pop(0.02, 0.12, 900)                                        # 0.0 화자 상자 통통
sweep(0.32, 500, 260, 0.35, 0.05)                                                 # 0.3 지친 눈
whoosh(0.78, 0.22, 0.25, up=False, seed=11); sweep(0.8, 1600, 200, 0.2, 0.08)      # 되감기 0.8~1.0
pop(1.92, 0.1, 2200)                                                              # 엄지 톡
sweep(2.15, 1600, 500, 0.25, 0.07); tong(2.4, 0.9, 150); pop(2.43, 0.18, 1300)     # 운동화 상자 '통' + 눈 뿅
pop(2.8, 0.05, 2600)                                                              # 깜빡
tong(3.45, 0.25, 240); pop(3.47, 0.1, 1100)                                       # 화자 눈 맞춤 통통
for tt, f in [(3.9, 170), (4.3, 200), (4.7, 160)]: sweep(tt - 0.22, 1500, 500, 0.2, 0.05); tong(tt, 0.75, f); pop(tt + 0.03, 0.12, 1200)  # 통·통·통
for k in range(4): sweep(5.3 + k * 0.13, 380 + 40 * (k % 2), 300, 0.12, 0.06)    # 카트 삐걱
boom(5.9, 0.9, 55, 0.8, 2.0); crack(5.9, 0.25)                                     # 카트 터짐
for k in range(4): tong(5.98 + k * 0.07, 0.55, 140 + 25 * k)                        # 상자 4개 쏟아짐
whoosh(8.63, 0.2, 0.1, seed=17)
whoosh(9.7, 0.25, 0.07, seed=18); whoosh(10.1, 0.25, 0.07, seed=19)               # 손 흔들기·고개 젓기
whoosh(10.15, 0.45, 0.14, seed=20); boom(10.6, 0.95, 48, 0.9, 2.2); tong(10.6, 0.6, 110)   # 가장 큰 상자 '쿵'
whoosh(11.58, 0.2, 0.1, seed=21)
for k in range(7): tong(12.4 + (k % 3) * 0.06 + (k // 3) * 0.45, 0.22, 230 + 30 * k); pop(12.42 + (k % 3) * 0.06 + (k // 3) * 0.45, 0.06, 1400)  # 통통 모여듦
whoosh(13.83, 0.2, 0.08, seed=22)
tone(15.5, 1319, 0.35, 0.16, 0.12); tone(15.62, 1760, 0.5, 0.16, 0.2)             # 띠링
tone(15.9, 659, 0.9, 0.26, 0.45); tone(16.25, 523, 1.0, 0.24, 0.5)                 # 딩동 (복도)
tone(16.9, 784, 0.7, 0.14, 0.3); tone(16.9, 988, 0.7, 0.1, 0.3)   # 팝 반짝
pop(17.2, 0.2, 1800)                                                               # 눈 동그래짐
chirp(17.6, 2400)                                                                  # 서로 눈 마주침
tone(18.4, 1568, 1.2, 0.28, 0.45); tone(18.4, 2093, 1.0, 0.1, 0.35)                # 엔딩 띵
pop(18.9, 0.06, 900)                                                               # 흘끔
sigh(19.2, 0.6, 0.5)                                                               # 푸우 (19.2: 끝 페이드 전)
hero = np.zeros(N, np.float32)
# --- 덕킹 제외 효과음 (video #1 반려: 눈 쏠림·톡이 음성에 묻힘) ---
_s = sfx; sfx = hero
chirp(7.5, 2000); sweep(7.47, 700, 1800, 0.13, 0.7); pop(7.58, 1.3, 1700)       # 눈 쏠림 '슉·뾱' (video #2 반려: 음성 쉼 7.55~7.65에 '뾱'을 두고 +5dB)
sweep(16.3, 700, 1700, 0.15, 0.2); pop(16.42, 0.2, 1800)                           # 눈 돌림
tong(16.8, 1.0, 420); pop(16.8, 0.45, 1500)                                        # 작은 상자 '톡' (주인 음성 16.95보다 0.15초 먼저)
sfx = _s
def gate(x, a, b, f=0.08):
    i0, i1 = int(a*SR), int(b*SR); k = int(f*SR)
    x[i0-k:i0] *= np.linspace(1, 0, k); x[i0:i1] = 0
gate(bgm, 0.8, 1.0, 0.04)
gate(bgm, 15.85, 16.8, 0.12)

i0, i1 = int(15.85*SR), int(16.82*SR); n = i1 - i0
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
fo = int(SR * 0.3); mix[-fo:] *= np.linspace(1, 0, fo)
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print('ok', len(mix) / SR)
