# 분위기 프리셋 (제안)

- **고정:** S1~S8과 잉크 굵기·명도는 분위기와 상관없이 같습니다.
- **분위기가 바꾸는 것:** 아래 칸들입니다.
- **어둡기를 만드는 순서:** 팔레트 명도 → 그림자·중간 틴트 → 안개·Vignette
  - 잉크를 밝히거나 후처리로 어둡게 누르지 않습니다(S4, S8).
- **구현 상태:** 안개는 현재 셀 셰이더에 없습니다(`unity-look.md`). 안개가 필요한 분위기는 Uber 셰이더가 나온 뒤에 만듭니다.

| 분위기 | Mood 줄 (Codex) | 주광 | 그림자 틴트 | 잉크 색상 | 발광 / Bloom | 안개 | 주의 |
|---|---|---|---|---|---|---|---|
| 밝은 낮 | bright clear midday, warm white sun | 따뜻한 흰빛, 고도 45° 안팎 | 청보라 | 남색 | 거의 없음 | 없음 | 넓은 밝은 면은 둘레 강조색으로 틀 |
| 노을 | late afternoon, warm brass sunlight, long soft-coloured shadows | 주황·황동, 고도 40° 이상 | 청록·보라 | 남색 | 약하게 | 옅은 복숭아(선택) | 긴 그림자가 전투영역을 덮지 않게 |
| 밤 축제 | festival night, cool moonlight with warm lantern pools | 남색 달빛 + 따뜻한 국소광 | 남보라, 바닥값 올림 | 보라빛 남색 | 발광체만 | 없음 | 어두운 면에 잉크가 묻히기 쉬움(S4) |
| 실내·던전 | dim interior lit by torches and glowing crystals | 약한 위쪽 빛, 국소광이 주인공 | 청록, 바닥값 올림 | 남색 | 횃불·수정 | 깊이 2단 | 국소광 웅덩이를 한 번만 단계로 끊기 |
| 눈 | snowy overcast daylight, cold white light | 차가운 흰빛 | 청록 | 남색 | 없음 | 흰색 2단 | 흰 바닥과 흰 둘레의 명도 분리(S7) |
| 수중 | underwater, teal light from above, drifting particles | 청록 위쪽 빛 | 남색 | 짙은 청록 | 약하게 | 깊이 3단 필수 | 먼 곳을 안개로 끊어 화면 정리 |
| 네온 SF | neon-lit night city, magenta and cyan signs | 약한 남색 | 남보라 | 남색 | 강하게(발광체만) | 옅은 보라 | 진한 색 면적 과다, 바닥 채도 |

**팔레트 구성 (아틀라스 32칸)**

| 역할 | 칸 수 |
|---|---|
| 주조색 | 12 |
| 보조색 | 8 |
| 강조색 (따뜻한 계열 1, 차가운 계열 1) | 4 |
| 금속·발광 | 4 |
| 중립 | 4 |

- 모든 칸은 S4의 스와치 휘도 하한 이상입니다(`blender.md`).
- 전투영역 바닥 색은 따로 정합니다. 채도는 둘레의 0.6배 이하(제안)이고, 명도는 둘레와 뚜렷이 다르게 합니다.
