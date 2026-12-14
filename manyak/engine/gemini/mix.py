#!/usr/bin/env python3
"""Gemini 클립을 3D 릴스 구간에 끼워 넣기.
python3 mix.py <posts_dir> <base_reel.mp4> <out.mp4> <spec.json>
spec: [{"slot":[6.0,9.4], "clip":"path.mp4", "in":0.5, "speed":1.0, "zoom":1.08}]
- 클립: speed 배속, 1080x1920 꽉 채움 + zoom(워터마크 여백 자르기, 중앙), 30fps, 소리 버림
- 그 구간에 scene.html HUD(투명) 덮기, 앞뒤 0.1초 화이트 플래시
- 오디오: base_reel 그대로(BGM·내레이션)"""
import json, subprocess, sys, os
pd, base, out, specp = sys.argv[1:5]
spec = json.load(open(specp)); here = os.path.dirname(os.path.abspath(__file__))
work = os.path.join(pd, 'gemini_work'); os.makedirs(work, exist_ok=True)
def run(c): print(' '.join(c)[:200]); subprocess.run(c, check=True)
segs = []
for k, s in enumerate(spec):
    a, b = s['slot']; d = b - a; sp = s.get('speed', 1.0); z = s.get('zoom', 1.08); ci = s.get('in', 0.0)
    hud = os.path.join(work, f'hud{k}');
    if not os.path.exists(os.path.join(hud, 'h_0000.png')):
        run(['node', os.path.join(here, 'hud_overlay.js'), os.path.join(pd, 'scene.html'), hud, str(a), str(b)])
    seg = os.path.join(work, f'seg{k}.mp4')
    vf = (f"[0:v]trim=start={ci},setpts=(PTS-STARTPTS)/{sp},fps=30,"
          f"scale=1080*{z}:1920*{z}:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,"
          f"trim=duration={d},setpts=PTS-STARTPTS,"
          f"fade=t=in:st=0:d=0.12:color=white,fade=t=out:st={d-0.12:.3f}:d=0.12:color=white[v];"
          f"[1:v]format=rgba[h];[v][h]overlay=0:0:format=auto,format=yuv420p[o]")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', s['clip'], '-framerate', '30', '-i', os.path.join(hud, 'h_%04d.png'),
         '-filter_complex', vf, '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-r', '30', seg])
    segs.append((a, b, seg))
inputs = ['-i', base]; fc = []; last = '0:v'
for k, (a, b, seg) in enumerate(segs):
    inputs += ['-i', seg]
    fc.append(f"[{k+1}:v]setpts=PTS-STARTPTS+{a}/TB[s{k}]")
    fc.append(f"[{last}][s{k}]overlay=0:0:enable='between(t,{a},{b-0.001})':eof_action=pass[m{k}]"); last = f'm{k}'
tmp = out.replace('.mp4', '.tmp.mp4')
run(['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '0:a',
     '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', '-movflags', '+faststart', tmp])
os.replace(tmp, out); print('done', out)
