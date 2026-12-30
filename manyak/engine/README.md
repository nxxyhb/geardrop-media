# 만약에 3D 미니 엔진

- `engine.js` — 순수 WebGL1 렌더러(UV구·반구·박스·원기둥·원판·삼각기둥·산 메시, Lambert+반구 앰비언트+Blinn 하이라이트+림라이트+거리 안개, 반투명 후처리), 임계감쇠 스프링 카메라(`springCamera`, 결정적), 시리즈 표준 캐릭터(`drawCharacter`: 큰 머리·단발·타원 눈+하이라이트·볼·입·눈썹·팔다리, 놀람/점눈/말하기, `sit` 앉은 자세), 군중용 `drawMini`(5 draw), `basis(pos, up, fwd, s)`.
- `hud.css` — **공통 HUD + 안전 영역**(EP03부터). 모든 글자 x 64..440(CSS), y 115..720. 배지·제목·카운터(제목 아래 가운데)·팝·자막·엔딩 카드. 장면에서 `<link rel="stylesheet" href="../../engine/hud.css">`로 불러오기.
- `render.js` — Playwright(swiftshader)로 `window.renderAt(t)`를 프레임마다 찍어 ffmpeg로 mp4. `node render.js scene.html out.mp4` / 키 프레임: `node render.js scene.html --shots dir 0 3 6`.
- `build_scene.py` — 장면 HTML의 `<script src>`·`<link rel="stylesheet">`를 인라인해 한 장짜리 scene.html 생성.
- `sound_ep02.py` — numpy 피치카토 BGM·효과음·내레이션 덕킹 믹스(에피소드마다 복사해 타이밍만 바꿔 쓰기).
- 장면 예시: `../posts/2026-11-20-dream-everyone-stares/scene.src.html` (EP03, 안전 영역 HUD). EP02 장면은 카운터가 left 20px라 안전 영역 위반 — 참고만.
- `fitcam.js` — (EP14) 컷 하나의 카메라 look 회전·fov를 격자 탐색해 모든 인물 머리(1.02R)가 x 50..490(CSS) 안이거나 완전히 밖이 되는 값을 찾음. 장면에 `window.SHOT_T0`·`window.shotCam(i,t)`·`__act.h3`(머리 월드 좌표)·`__act.cam`이 있어야 함. `node fitcam.js scene.html <컷번호> [꼭 보여야 할 who,...]`
