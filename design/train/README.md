# 3장 기차: 이음매 없는 장면 만들기

앱에서 쓰는 것은 `scenes.js`(기차 부분)와 `img/ui/train/*.webp`이고, 여기 있는 것은 그 그림을 다시 만드는 도구예요.
새로 생성한 그림은 없어요. 배경은 Flow로 그린 `img/ui/pic-train.webp`에서 기차를 지워 이었고, 기차는 그 그림을 본떠 만든 Blender 모형이에요.

1. `python3 bg.py`: 기차와 풍차 날개를 뺀 배경 `bg.png`, 날개 `rotor.png` (선로 모양은 `path.py`)
2. `blender -b -P train.py -- $PWD/r -56 152 4`: 기관차와 칸 4개를 4도마다 그림
3. `python3 pack.py r ../../img/ui/train`: 시트로 묶고, `scenes.js`의 CELL·PATH 값을 출력

보기: `../scenes/sample.html`을 브라우저로 열어요. 선로를 바꾸면 세 단계를 다시 하고 `scenes.js`의 값도 바꿔요.
