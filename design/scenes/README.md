# 1·2·4·5장: 이음매 없는 장면 만들기

앱에서 쓰는 것은 `scenes.js`, `scenes-data.js`, `img/ui/scene/*.webp`이고, 여기 있는 것은 그 조각을 다시 만드는 도구예요.
새로 생성한 그림은 없어요. Flow로 그린 `img/ui/pic-*.webp`에서 움직일 조각을 오려 내고(macOS Vision, `seg.swift`), 빈자리는 둘레 그림으로 메웠어요.

- `pieces.py`: 조각 자리와 움직임. 모든 `n`은 한 바퀴(24초)에 되풀이하는 횟수라서 정수여야 끝과 처음이 이어져요
- `python3 cut.py [kingdom brick chef yi]`: 배경, 조각 모음, `scenes-data.js`를 다시 만듦 (Mac에서만)
- `python3 sample.py`: 다섯 장을 한 번에 보는 `sample.html`(파일 하나로 열림)

고친 뒤에는 `sw.js`의 캐시 번호와 `index.html`의 `?v=`를 올려요.
