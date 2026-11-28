# 컨셉 이미지 프롬프트용 화풍 블록 (Codex, scene-refine G0)

- 최종 장면 프롬프트 끝에 아래 블록을 **그대로** 붙입니다.
- 바꾸는 것은 `Mood` 줄 하나입니다. `moods.md`에서 고릅니다.
- **그림도 함께 넘깁니다.** 글만으로는 화풍이 전해지지 않습니다. `ref_full_harbor.png`, `ref_full_street.png`와 확대 조각 2~3장(`ref_ink_on_lit.png`, `ref_ink_on_shade.png`, `ref_swatches.png`)을 첨부하고, "선과 음영 방식, 칠의 밀도, 둘레가 채워진 정도를 맞추고 색·시간대·소재·프랍은 따라 하지 않는다"고 적습니다(`scene-refine`의 컨셉 이미지 절).
- 이 블록은 화풍만 정합니다. 장면 내용과 구역은 구역표가 정하고, 구역표가 이미지보다 우선합니다.

```
Style (fixed): real-time 3D game screenshot, cel-shaded cartoon.
Every surface reads in exactly three flat tones (light / half / shadow) with hard edges.
Shadows are hue-shifted colour, never grey or black.
Bold dark navy ink outline of even width around every object and along hard creases.
Large simple chunky shapes with exaggerated proportions, either faceted low-poly or smooth rounded masses; no small parts.
Textures are broad flat colour with soft large mottling; no fine noise, no photo texture, no gloss or specular.
The central battle floor is calmer than its surroundings but still painted: lower saturation, low pattern contrast, each stone, tile or plank readable, no markings.
The surroundings are fully dressed with many different kinds of props, like the attached full-frame references.
Not a hand-painted illustration: no visible brush strokes across the image, no painterly blur.
Mood (theme): <moods.md 한 줄>
```

**불일치 기록:** 컨셉 이미지가 블록과 다르면(예: 붓 터치가 많음) 이미지를 다시 만들거나, 브리프의 불일치 목록에 "제작은 화풍 블록을 따른다"고 적습니다.
