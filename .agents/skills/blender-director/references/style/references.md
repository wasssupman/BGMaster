# 화풍 레퍼런스 (출처 확인됨, 2026-11-26)

- **포함 기준:** 열어서 확인한 출처만 넣었습니다.
- **출처 표시:** "1차"는 개발자·아티스트 본인의 자료, "2차"는 강연이나 인터뷰를 요약한 기사입니다.
- **화풍 기준은 `style-guide.md`의 시안 그림입니다(2026-11-28).** 레퍼런스 게임은 사용자가 정한 Wanderburg(Steam 3624140)와 Lost Castle 2(Steam 2445690)이고, 시안에는 두 게임의 Steam 스토어 스크린샷을 붙였습니다.
- 아래 표는 기법을 찾아볼 때 쓰는 배경 자료이고, 규칙이 아닙니다. 표 안의 S1~S8 언급은 폐기된 이전 규칙입니다.
- **상세와 미확인 목록:** `reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`

## 게임·강연

| 작품 | 가져올 것 | 출처 |
|---|---|---|
| Guilty Gear Xrd, GDC 2015 (Motomura) | 경계값·광원·법선 통제, 버텍스 컬러로 그늘 구역, 그림자 = Base × Tint, "every thing on screen has to be an intentional choice" | 1차 [Handout](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) |
| Team Fortress 2, NPAR 2007 | "Shadows go to cool, not black", 칠한 1D 램프, 시각 노이즈 최소, 차분한 바탕색 + 작은 강조색 | 1차 [Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf) |
| BLUE PROTOCOL, CEDEC 2020·2021 | BaseColor에서 색상 이동한 그림자, 툰 면 자기 그림자 제거, 깊이·ID·법선 선, 거리별 그림자 색, 시간대 후처리 | 2차 [GameBusiness](https://www.gamebusiness.jp/article/2021/09/13/19051.html), [CGWORLD](https://cgworld.jp/feature/202011-cedec2020-bluep.html) |
| Genshin Impact, Unite Seoul 2020 | "Systematic transformation", 구역별 안개, 그늘 속 물체에 AO | 1차 [Slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi) |
| Sable, GDC 2022 | 선을 거리로 약하게, 바이옴별 안개, 달빛 그림자 | 2차 [Game Developer](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability) |
| Hi-Fi RUSH, GDC 2024 | 캐릭터와 환경에 같은 툰 렌더러 | 2차 [80.lv](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style) |
| Borderlands 포스트모템 | "color up", 디테일을 잉크로 그려 노멀맵 생략 | 1차 발췌 [Game Developer](https://www.gamedeveloper.com/game-platforms/postmortem-highlights-behind-the-scenes-of-i-borderlands-i-) |
| Valkyrie Elysium 외 (Epic Games Japan) | 배경 선을 캐릭터와 다르게 생성, 그림자 영역 색 추가 | 2차 [Docswell](https://docswell.com/s/EpicGamesJapan/5DEVPV-2023-12-01-082936) |
| League of Legends 협곡, 원소 협곡 (Riot) | 배경은 "canvas", 가독성 계층, "이 테마의 꽃", 안개가 게임플레이를 가린 실패 | 1차 [Riot archive](https://archive.runeterra.net/na/riot-official/5E5saupc), [Riot](https://www.leagueoflegends.com/en-us/news/dev/unleashing-the-elements/) |
| Dead Cells | 그라디언트 맵으로 바이옴 전환, 위험 요소에 채도·대비 집중 | 1차 [Game Developer](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-) |
| Wanderburg (Randwerk, 2026 앞서 해보기) | 고정 하이앵글 카메라 사례. 매끈하고 둥근 카툰 덩어리, 넓은 색면, 둘레보다 조용한 바닥, 후처리 없이 팔레트와 발광만으로 바꾸는 분위기(초원·사막·밤). **가져오지 않음:** 잉크 없음, 검정에 가까운 드리운 그림자. 선과 그림자 색은 Harbor 기준(S2, S3) | 스토어 스크린샷 관찰, 개발 자료 없음 [Steam](https://store.steampowered.com/app/3624140) |
| Wind Waker HD (Iwata Asks) | 여러 타이틀에 거의 같은 셰이더 | 1차 [Iwata Asks](https://www.nintendo.com/en-gb/Iwata-Asks/Iwata-Asks-The-Legend-of-Zelda-The-Wind-Waker-HD/The-Legend-of-Zelda-The-Wind-Waker-HD/4-Archaeology/4-Archaeology-807275.html) |

## 애니메이션

| 작품 | 가져올 것 | 출처 |
|---|---|---|
| Spider-Man: Into / Across the Spider-Verse | 매끈한 그라디언트 금지, 해칭·도트, 전담 잉크팀, 캐릭터는 밝은 바탕에 어둡게 또는 어두운 바탕에 밝게 | [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html), [befores & afters](https://beforesandafters.com/2023/06/28/this-was-the-first-cg-animated-movie-ive-ever-heard-of-that-actually-had-a-dedicated-inking-team/) |
| The Mitchells vs. the Machines | 표면 색을 물려받는 선, "detailed in order to simplify" | [befores & afters](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/), [SIGGRAPH Blog](https://blog.siggraph.org/?p=13404) |
| Puss in Boots: The Last Wish | 물체 공간에 고정한 붓 자국, 선의 의도적 끊김, 거리별 디테일 | [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish) |
| TMNT: Mutant Mayhem | 조명마다 따로 양식화, "No unjustified rim lights", 타일·범프 맵 없음 | [Mikros](https://www.mikrosanimation.com/en/news/before-and-afters-we-wanted-to-imply-teenage-imperfection-everywhere/) |
| Arcane (Fortiche) | 3D 세트에 칠한 그림 투사, 세력별 팔레트와 형태 언어 | [80.lv](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds), [Netflix Tudum](https://www.netflix.com/tudum/features/arcane-season-two-behind-the-scenes) |
| Klaus (SPA Studios) | "simplify the shading", 그림자 모양 디자인, 컬러 바이블 + 컬러 스크립트 | [befores & afters](https://beforesandafters.com/2019/11/14/heres-what-made-the-2d-animation-in-klaus-look-3d/), [Cartoon Brew](https://cartoonbrew.com/feature-film/how-klaus-draws-on-centuries-old-artistic-principles-to-push-2d-animation-forward-182325.html) |
| 宝石の国 (Orange) | 정해 둔 색(色指定)을 물리보다 우선, 커스틱 계조화, Pencil+ 선 | [CGWORLD](https://cgworld.jp/feature/201710-cgw231T2-houseki.html) |
| Sanzigen, Polygon Pictures | 그라디언트 대신 적은 그림자 색, 셀 룩 = 윤곽선 + 툰 셰이딩 + 프레임 감소 | [pixivision](https://www.pixivision.net/en/a/3122), [Kobe Univ.](https://main.h.kobe-u.ac.jp/kobe_studio_seminar/articles/published/20161007_yamamori) |

## 구현 자료 (Unity URP)

- **선 추출 분류:** SIGGRAPH 2008 "Line Drawings from 3D Models" [Notes](https://gfx.cs.princeton.edu/proj/sg08lines/lines-8-algorithms.pdf)
- **URP 툰 예제:** NiloCat URP Toon Lit 예제 [GitHub](https://github.com/ColinLeung-NiloCat/UnityURPToonLitShaderExample)
  - 광원 루프는 Forward+에서 점광을 빠뜨리므로 그대로 복사하지 않습니다.
- **Unity Toon Shader:** [Manual](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/index.html), [Outline](https://docs.unity3d.com/Packages/com.unity.toonshader@0.11/manual/Outline.html)
- **단계 경계 안티에일리어싱:** Roystan [Toon shader](https://roystan.net/articles/toon-shader/), Prideout `fwidth` [Blog](https://prideout.net/blog/old/blog/index.html@p=22.html)
- **URP 17.x 조건:**
  - Forward+ `LIGHT_LOOP_BEGIN`: [RealtimeLights.hlsl](https://github.com/Unity-Technologies/Graphics/blob/6000.0/staging/Packages/com.unity.render-pipelines.universal/ShaderLibrary/RealtimeLights.hlsl)
  - SRP Batcher: [SRP Batcher 조건](https://docs.unity3d.com/6000.2/Documentation/Manual/SRPBatcher-Materials.html)
  - 안개 `MixFog`: [ShaderVariablesFunctions.hlsl](https://github.com/Unity-Technologies/Graphics/blob/master/Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderVariablesFunctions.hlsl)

## 1차 자료를 찾지 못해 뺀 것

- **게임:** Breath of the Wild의 음영 기법, 원작 Wind Waker, Okami, Jet Set Radio, Tunic, Cult of the Lamb, Hades II, Ni no Kuni, Dragon Quest XI, Honkai: Star Rail, Fortnite, Overwatch
- **세부 내용:** Borderlands 선 방식 세부, Hi-Fi RUSH 밴드·선 수치
- 근거 없이 가이드에 넣지 않습니다.

## 사용자 지시로 뺀 것

- **The Dragon Prince:** 2026-11-26 사용자가 레퍼런스에서 빼라고 함. 조사 보고서에는 기록으로만 남아 있습니다.
