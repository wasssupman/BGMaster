# 실시간 3D 그림풍(페인터리·일러스트) 배경: 셰이더·후처리 기법, URP 모바일 구현과 비용

> 조사 범위: 기존 보고서 `reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`(그림자 색, 선, 칠한 디테일, 국소광, 가독성)가 다룬 내용은 다시 조사하지 않았고, 거기서 확인된 출처는 **[기존 보고서 출처]**로 표시해 짧게만 다시 썼습니다. 이번에 직접 연 출처는 **[직접 열람]**, 검색 결과 요약으로만 확인한 출처는 **[검색 요약]**으로 표시합니다. 검색 요약은 원문을 열어 확인하지 못했으므로 신뢰도가 한 단계 낮습니다.
> 프로젝트 맥락: Unity 6000.6 URP 모바일, 고정 카메라(피치 45°, 요 30°), 해질녘 뉴욕 거리, 공용 Theme Cel(밴드 임계값, 그림자 단계, shade/mid/sun 색, 앰비언트), 화면 공간 외곽선, SMAA, 블룸, 비네트, 스플릿 토닝, 낮은 대비. 공용 셰이더·빌더 변경은 사용자 결정, 테마 로컬 설정과 후처리 볼륨은 자유.

## 질문 1. 출시작·문서화된 제작에서 실제로 쓰인 기법은 무엇이고, 각각 어떻게 구현하나 (기법 카탈로그)

### Takeaway
1차 자료로 확인되는 "그림풍"의 핵심은 화면 전체 필터가 아니라 **조명 단계를 아티스트가 칠한 램프·색으로 바꾸는 것(TF2, Honkai 3rd, Dead Cells)**과 **필터를 특정 층(원경·배경)에만 거는 것(BLUE PROTOCOL의 원경 SNN, Tales of Arise의 배경 수채)**입니다. 쿠와하라·수채 필터는 연구(Kyprianidis 2009, Montesdeoca 2016–2018)와 오프라인·DCC 쪽에 문서가 많고, 출시된 모바일 게임에서 화면 전체 쿠와하라를 쓴 1차 기록은 찾지 못했습니다.

### Cited Findings

**A. 램프 / 그라디언트 맵 음영**
- TF2는 Half Lambert(N·L×0.5+0.5, 제곱)를 아티스트가 칠한 1D "diffuse light warping" 텍스처에 통과시킨다. 텍스처는 "오른쪽 회색 그라디언트, 왼쪽 차가운 그라디언트, 가운데 작은 붉은 터미네이터 영역"으로 되어 있고 셰이더가 2를 곱해 최대 2배 과노출까지 칠할 수 있다 — [Illustrative Rendering in Team Fortress 2 (NPAR 2007)](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf) [기존 보고서 출처]
- miHoYo의 Honkai Impact 3rd(崩壊3rd) Unite Tokyo 2018 강연은 "From mobile to high-end PC"를 표방하며, 캐릭터 음영에 "Multi ramp shading with Brush style", diffuse와 specular에 따로 쓰는 "Multi-channel 2D Ramp"("Multi-channel shading for precise color control", "Fast Intuitive feedback")를 슬라이드에 적었다. 램프를 1·2·3겹으로 쌓는 예와 "Hard 2D Diffuse ramp"를 램프 마스크로 "Soft Ramp"로 바꾸는 비교가 있다. "Brush style"의 구체 구현은 슬라이드에 없다 — [【Unite Tokyo 2018】『崩壊3rd』開発者が語るアニメ風レンダリングの極意 (Docswell)](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]
- Dead Cells는 그레이스케일 텍스처 + 그라디언트 맵으로 바이옴 인상을 바꿨다 — [Game Developer, Art Design Deep Dive: Dead Cells](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-) [기존 보고서 출처]
- Guilty Gear Xrd는 버텍스 컬러로 음영 임계값을 오프셋해 그림자 모양을 손으로 정했다 — [GGXrd GDC 2015 handout (archive)](https://web.archive.org/web/20160625164616id_/http://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf) [기존 보고서 출처]

**B. 색상 이동(hue shift) 음영, 터미네이터 채도**
- TF2: 따뜻함→차가움 색상 이동, 그림자는 차가운 색, 램프 가운데의 "작은 붉은 터미네이터 영역"(피부 아래 산란 같은 따뜻한 경계) — [TF2 Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf) [기존 보고서 출처]
- Genshin Impact는 셰이더 안에서 hue shift를 흉내 내 "assets need no changes"가 되게 했고, "Systematic transformation allows the resulting picture to appear more unified"라고 썼다. ACES 톤매핑은 거부했다 — [miHoYo, Unite 2020 "From Mobile to Console" slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi) [기존 보고서 출처]
- Honkai 3rd 강연은 애니풍 AO에 "HVS color shift off on" 토글을, 이미지 공간 외곽선에 "HVS tweak"을 적었다(그림자 본체의 색상 이동 방법은 슬라이드에 없음) — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]

**C. 붓 자국으로 음영 경계 깨기, 칠한 stroke 마스크**
- Honkai 3rd는 머리카락 하이라이트 띠에 "Jitter noise on highlight strips"를 적용하고 지터 맵으로 무작위성을 줬다 — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]
- The Mitchells vs. the Machines는 그림자 밀도를 따르는 붓 자국을, Puss in Boots: The Last Wish는 레퍼런스 공간(물체에 붙는 공간)에 고정한 stamp map을 썼다 — [befores & afters, Mitchells](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/), [befores & afters, Puss](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish) [기존 보고서 출처]
- Spider-Verse는 매끈한 그라디언트를 금지하고 해칭·도트로 대신했으며 Nuke 도구 이름이 "Hatcher and Thresher"(명암 값으로 해칭 텍스처를 임계 처리)였다 — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html) [기존 보고서 출처]
- Substance 3D Painter의 Stylization 필터는 텍스처 레이어에 붓 자국, 매끄러움 변화, 색 재매핑, **구운 조명(baked lighting)**을 넣고, "Brush Strokes In Lighting" 값으로 구운 조명 안의 붓 자국 정도를 정한다 — [Adobe, Stylization filter](https://helpx.adobe.com/substance-3d-painter/features/effects/filter/stylization-filter.html) [검색 요약]
- Blender Studio의 무료 Brushstroke Tools는 브러시 아틀라스 텍스처로 절차적 붓 스타일을 만든다 — [Blender Studio, Brushstroke Tools](https://studio.blender.org/tools/addons/brushstroke_tools) [검색 요약]
- UE5용 상용 후처리 CelPaint는 페인터리 붓 필터와 셀 밴딩을 합치고, 밴딩을 기본 텍스처·동적 조명·최종 화면 휘도의 별도 채널로 나눈다 — [Fab listing](https://www.fab.com/listings/8bc50aab-9774-425c-9e97-66d68667ee25) [검색 요약]
- 붓 노이즈로 **조명 단계(light step)를 직접 깨는** 튜토리얼·1차 자료는 이번 검색에서 찾지 못했다(아래 Gaps).

**D. 화면 공간 페인터리 필터(쿠와하라, 유화, 수채)**
- BLUE PROTOCOL은 원경 바위를 SNN(Symmetric Nearest Neighbor) 후처리 필터로 평평하게 만들었다. 즉 화면 전체가 아니라 원경에만 썼다 — [CGWORLD, CEDEC 2020 BLUE PROTOCOL](https://cgworld.jp/feature/202011-cedec2020-bluep.html) [기존 보고서 출처]
- Kyprianidis, Kang, Döllner의 "Image and Video Abstraction by Anisotropic Kuwahara Filtering"(Computer Graphics Forum 28(7), Pacific Graphics 2009)은 페인터리 영상 추상화를 위한 기법이고 "GPU implementation … processes video in real-time"이라고 밝힌다. 같은 내용의 GPU Pro(2010) 장 "Anisotropic Kuwahara Filtering on the GPU"가 있다. 이번 조사에서 ms 수치는 얻지 못했다(원문 PDF 404) — [Eurographics DL](https://diglib.eg.org/handle/10.2312/CGF.v28i7pp1955-1963), [hgpu.org](https://hgpu.org/?p=3169) [검색 요약]
- Blender 실시간 컴포지터는 GPU 비등방 쿠와하라를 넣었고, 속도 개선 PR에서 비등방 버전이 "4x faster"가 된 대신 결과가 "less accurate"해졌다고 개발 스레드가 전한다(절대 ms 없음) — [Blender PR #108796](https://projects.blender.org/blender/blender/pulls/108796), [Blender PR #110786](https://projects.blender.org/blender/blender/pulls/110786), [devtalk](https://devtalk.blender.org/t/compositor-new-node-kuwahara-filter/29205) [검색 요약; PR 본문은 403]
- Tales of Arise(UE4)의 "Atmosphere Shader"(CEDEC 2019 발표)는 층을 나눈 커스텀 음영 셰이더에서 출발했고, **전경 캐릭터·환경은 더 사실적으로, 배경은 더 수채화답게** 했다. 같은 강연을 다룬 글은 수채·손그림 느낌을 주는 색 조정 필터와 화면 전체를 "airy"하게 만드는 안개 효과를 적었다. 프로듀서 富澤祐介는 중경에 풍부한 조명과 볼류메트릭 안개를 썼다고 했고, 이 셰이더는 이후 시리즈에도 쓰되 리메이크에는 쓰지 않는다고 했다 — [Bandai Namco EU, Tales of Arise TGS 2019](https://en.bandainamcoent.eu/tales-of/news/tales-of-arise-tgs-2019), [Wccftech](https://wccftech.com/tales-of-arise-graphics-remakes/), [inside-games](https://www.inside-games.jp/article/2021/08/28/134024.html) [검색 요약; CEDEC 슬라이드 원문 미확인]
- Montesdeoca 등의 실시간 수채 연구: 2016 시스템은 손떨림, 안료 난류(pigment turbulence), 번짐, **가장자리 어둡게(edge darkening)**, 종이 왜곡, 입상(granulation)을 실시간으로 Maya에서 구현했고 "scales well with scene complexity"라고 한다. 2017 후속 논문("Edge- and substrate-based effects for watercolor stylization", NPAR 2017)은 가장자리 어둡게와 종이 입상을 개선하고 **오브젝트 공간에서 공간적으로 일관되며 국소적으로 조절 가능한** 직접 양식화 파이프라인으로 합쳤다. 2018 MNPR 프레임워크는 수채·유화·목탄 파이프라인을 지원한다 — [Eurographics DL, NPAR 2017](https://diglib.eg.org/handle/10.2312/npar2017a02), [NTU repository](https://dr.ntu.edu.sg/server/api/core/bitstreams/81a53675-526a-4be8-bb80-34bea86e872b/content) [검색 요약]

**E. 그림처럼 읽히는 외곽선**
- Honkai 3rd의 이미지 공간 외곽선은 "Constant performance"(화면 해상도에만 비례)라고 적혀 있다 — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]
- Sable은 거리에 따라 선 불투명도를 줄였고, Mitchells는 표면 색을 물려받아 조금 더 어두운 선을, Puss는 의도적인 선 끊김을 썼다 — [Game Developer, Sable GDC 2022](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability), [Mitchells](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/), [Puss](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish) [기존 보고서 출처]

**F. 컬러 그레이딩, 블룸, 안개, 피사계 심도**
- BLUE PROTOCOL은 평평한 칠을 부드럽게 하는 화면 그라디언트(パラ)와 아침·낮·저녁·밤 후처리 블렌딩을 썼고 풀은 멀수록 색 정보를 줄여 밝은 연두로 옮겼다 — [CGWORLD](https://cgworld.jp/feature/202011-cedec2020-bluep.html) [기존 보고서 출처]
- Honkai 3rd 블룸은 1/8, 1/4, 1/16, 1/32 크기에서 만들어 추출·합성 후 원본에 더하고, 반사·왜곡 패스와 합쳐 최종 장면을 만든다. 반사는 "1/3 or lower resolution", 피사계 심도는 "Dynamic Res based on blur size"(블러 크기에 따라 해상도 변경) — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]
- Sable과 Genshin은 안개를 바이옴·구역별 조절값으로 썼다(Sable: 원거리 안개가 가독성에 "really, really key") — [Sable](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability), [miHoYo](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi) [기존 보고서 출처]
- HD-2D: Dragon Quest III HD-2D Remake 프로듀서 早坂将昭는 피사계 심도가 HD-2D에서 "extremely important"하다고 했다 — [PlayStation Blog, 2024-11-08](https://blog.playstation.com/2024/11/08/dragon-quest-iii-hd-2d-remake-interview-how-the-classic-rpg-was-revamped-for-its-ps5-debut/) [검색 요약]. Octopath Traveler의 高橋는 UE4가 잘하는 3D 표현·효과를 도트 그림과 합치려 했다고 했다 — [Unreal Engine spotlight (ja)](https://www.unrealengine.com/spotlights/octopath-traveler-s-hd-2d-art-style-and-story-make-for-a-jrpg-dream-come-true?lang=ja) [검색 요약]. Octopath Traveler II 초기에는 깊이감이 부족했고, 이후 해상도·채도를 지나치게 올려 도트 그림의 매력을 잃었다가 되돌렸다는 Famitsu 인터뷰 보도가 있다 — [Siliconera](https://www.siliconera.com/?p=683405) [검색 요약]. "tilt-shift"라는 명칭을 HD-2D 개발자가 직접 쓴 1차 자료는 찾지 못했다.
- Arcane은 3D 세트에 매트 페인팅을 투사했다(고정 시점용 "그려서 입히기"의 선례) — [80.lv, Arcane backgrounds](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds) [기존 보고서 출처]

### Inferences
아래 표는 위 출처와 일반적인 셰이더 지식을 합친 **구현 메모**입니다. 수식·비용 등급은 이번 조사에서 수치로 확인한 것이 아니라 추론입니다(확인된 수치는 질문 2). "적용 위치"는 프로젝트 규칙 기준입니다: **볼륨**(테마 로컬 후처리 볼륨, 자유) / **테마 로컬**(테마 폴더의 렌더러 기능·텍스처·버텍스 컬러, 자유) / **공용**(Theme Cel·공용 빌더 변경, 사용자 결정).

| 기법 | 보이는 효과 | 구현 요점 | 모바일 비용(추론) | 적용 위치 | 근거 |
|---|---|---|---|---|---|
| 램프 텍스처 음영 | 밴드 경계와 색을 그림처럼 직접 칠함 | `ndl = dot(N,L)*0.5+0.5` (그림자 감쇠 곱) → `tex2D(_RampAtlas, float2(ndl, row))`. 재질마다 아틀라스의 한 줄(256×N 한 장). 하드 밴드는 램프를 계단으로 칠하고 포인트 샘플, 소프트는 바이리니어 | 픽셀당 텍스처 1탭. 현재 임계값·smoothstep 방식과 거의 같음 | 공용(현재 Theme Cel은 임계값 방식이라 램프 입력 추가는 셰이더 변경) | TF2, Honkai 3rd |
| 그라디언트 맵(물체) | 그레이스케일 텍스처를 테마 팔레트로 재색 | `tex2D(_GradMap, float2(luma(albedo), row))` | 1탭 | 공용 | Dead Cells |
| 터미네이터 색·채도 띠 | 명암 경계에 따뜻하고 채도 높은 띠, "피부 아래 산란" 느낌 | `band = saturate(1 - abs(ndl - t)/w)`; `col += warmTint*band` 또는 `col = lerp(luma, col, 1 + s*band)`. 램프 방식이면 램프 가운데를 붉게 칠하는 것으로 끝 | ALU 몇 개 | 공용(램프가 있으면 테마 로컬 텍스처만으로 가능) | TF2 |
| 그림자 색상 이동 | 그림자가 검정·회색이 아닌 차가운 색 | 이미 Theme Cel의 shade/mid/sun 색이 이 역할. 추가로 할 일은 테마 볼륨의 스플릿 토닝으로 그림자 쪽을 한 번 더 미는 것 | 0(이미 있음) | 볼륨 | Genshin, TF2 |
| 붓 자국으로 경계 깨기 | 밴드 경계가 붓 끝처럼 들쭉날쭉 | `t' = t + (brush(worldPos·k) - 0.5)*amp`. 붓 텍스처는 월드/트라이플래너나 UV 공간에 고정(화면 공간 금지: 물체가 움직이면 헤엄침). 진폭은 경계 근처에서만 | 1–3탭(트라이플래너면 3) | 공용(경계 노이즈 입력) | Honkai 3rd 지터, Puss stamp map, Mitchells |
| 칠한 stroke·해칭 마스크 | 그림자 안에 붓 결·해칭 | stroke 텍스처를 조명 값으로 임계 처리(`step(stroke, 1-light)`) | 1탭 | 공용 | Spider-Verse "Hatcher and Thresher" |
| 조명을 알베도에 굽기 | AO·바운스·붓 결이 텍스처에 칠해짐 | Substance Stylization의 구운 조명 + Brush Strokes In Lighting, 또는 Blender 베이크 후 Codex 리페인트 | 0(텍스처 예산만) | 테마 로컬 | Substance, TF2 |
| 모서리·곡률 하이라이트 | 모서리가 붓으로 밝게 찍힘 | 곡률 맵을 텍스처에 굽거나 버텍스 컬러 채널에 저장. 카메라 고정이라 `1-N·V` 림도 사실상 정적 → 굽기 가능 | 0–1탭 | 테마 로컬(텍스처) | BLUE PROTOCOL 모서리 강조(기존 보고서) |
| 그림 같은 외곽선 | 검정이 아닌 색 선, 멀수록 옅게, 군데군데 끊김 | 선 색 = 표면색×0.5–0.7, 깊이로 불투명도 감쇠, 선 마스크에 저주파 노이즈 임계로 끊김 | 기존 외곽선 패스에 ALU 조금 | 테마 로컬(외곽선이 테마 렌더러 기능이면) | Sable, Mitchells, Puss |
| 쿠와하라(고전) | 색면이 붓 자국처럼 뭉개짐, 가장자리는 유지 | 4개 사분면의 평균·분산 → 분산이 가장 작은 사분면 평균. 반경 r이면 대략 4(r+1)² 탭 | **무거움**: r=3이면 픽셀당 64탭 | 테마 로컬 렌더러 기능 | Kyprianidis 계열 |
| 비등방 쿠와하라 | 붓 방향이 윤곽을 따라 흐름, 유화 느낌 | 구조 텐서 → 가우시안 평활 → 방향·이심률 → 타원 커널 8섹터 가중 평균. 패스 3–4개 | **가장 무거움** | 테마 로컬 | Kyprianidis 2009 |
| SNN | 질감을 평평한 색면으로, 쿠와하라보다 덜 붓 같음 | 대칭 쌍마다 중심에 가까운 쪽 선택 후 평균 | 중간–무거움(반경 2면 12쌍 = 24탭) | 테마 로컬 | BLUE PROTOCOL 원경 |
| 수채 가장자리 어둡게 | 색면 경계에 안료가 고인 진한 테 | `edge = blur(C) - C` 차이로 경계 검출 → 경계에서 색을 곱해 어둡게. 또는 물체 ID/깊이 경계 사용 | 블러 1회 + 1패스 | 테마 로컬 | Montesdeoca |
| 종이 질감 오버레이 | 종이 결, 입상 | `C *= lerp(1, paper, g*(1-luma(C)))` 어두운 곳에 더 강하게. 화면 고정 텍스처 | 1탭 | 테마 로컬(또는 UI 층) | Montesdeoca |
| LUT 그레이딩 | 전체 색조, 그라디언트 맵 느낌 | URP Color Lookup에 외부에서 만든 LUT(중립 LUT 띠에 Photoshop 그라디언트 맵·커브를 적용) | 거의 0(기존 그레이딩과 합쳐짐, 아래 질문 2 참고) | 볼륨 | Genshin, BLUE PROTOCOL 시간대 후처리 |
| 스플릿 토닝·선택 채도 | 그림자 파랑/하이라이트 주황 등 | URP Split Toning, Color Adjustments, Hue vs Sat 커브 | 그레이딩 LUT에 합쳐지면 거의 0 | 볼륨 | — |
| 블룸 모양 | 네온·가로등의 번짐 | 임계값 높게(광원만), 틴트, Scatter. 모바일은 Dual/Kawase, Quarter | 질문 2 수치 | 볼륨 | Honkai 3rd, Unity 문서 |
| 높이·거리 안개, 대기 원근 | 멀수록 하늘색으로, 낮은 곳에 안개 | 정점 단계에서 `f = saturate((d-d0)/dr) * saturate((h0-y)/hr)` 후 원거리에서 채도도 낮춤. URP 내장 안개는 거리 안개뿐이라(일반 지식, 이번에 문서 미확인) 높이 안개는 셰이더나 전체 화면 패스 필요 | 정점 안개는 거의 0, 깊이 재구성 전체 화면 패스는 1패스 | 공용(셰이더) 또는 테마 로컬(전체 화면 패스) | Sable, Genshin, Tales of Arise |
| 하늘·배경 그라디언트 | 해질녘 하늘 띠 | 피치 45° 고정 카메라는 하늘을 거의 보지 않음 → 세계 가장자리 건물 실루엣 뒤 배경 카드나 그라디언트 스카이박스 | 낮음 | 테마 로컬 | — |
| 비네트 | 시선을 가운데로 | URP Vignette | 거의 0(on-tile 가능) | 볼륨 | Unity 문서 |
| 피사계 심도·틸트시프트 | 디오라마 느낌, 원경 흐림 | 고정 카메라면 깊이 대신 **화면 Y 마스크** 가우시안을 저해상도로. 또는 원경 텍스처를 처음부터 흐리게 칠함 | Gaussian DoF는 중간, Bokeh는 모바일 비권장 | 볼륨(Gaussian DoF) / 테마 로컬(Y 마스크) | HD-2D, Honkai 3rd, Unity 문서 |
| 디더링·그레인 | 안개·하늘 그라디언트 밴딩 숨김, 종이 질감 | URP 카메라 Dithering, Film Grain(일반 지식, 이번에 비용 미확인) | 낮음(1탭) | 볼륨/카메라 | — |

- 이 프로젝트는 Theme Cel이 이미 밴드 + 그림자 색 + 앰비언트를 가지고 있어서, **"그림풍"으로 가는 가장 싼 한 걸음은 공용 셰이더에 붓 노이즈 경계(월드/UV 고정)와 터미네이터 띠 두 입력을 더하는 것**이고, 이것은 사용자 결정 사항입니다. 공용 셰이더를 건드리지 않고 할 수 있는 것은 텍스처(조명·곡률·붓 결 굽기), 볼륨(LUT·스플릿 토닝·블룸·비네트·Gaussian DoF), 테마 로컬 전체 화면 패스(SNN/쿠와하라/종이)입니다.

### Gaps
- Genshin Impact의 **재질별 램프 텍스처**(커뮤니티 분석에 흔히 나오는 그림자 램프)는 이번에 miHoYo 1차 자료로 확인하지 못했습니다. 확인된 miHoYo 1차 자료는 Honkai 3rd Unite 2018 슬라이드의 "Multi-channel 2D Ramp"뿐입니다.
- Hi-Fi Rush(GDC 2024)의 밴드·후처리 세부, Okami의 수묵·종이 필터, Wind Waker/BotW 셰이딩, Eastward, Tunic, Ni no Kuni, Valorant, Cookie Run: Kingdom 등 Devsisters 타이틀의 그림풍 기법은 1차 자료를 찾지 못했습니다(기존 보고서도 Okami, Ni no Kuni를 같은 이유로 뺐음).
- Tales of Arise CEDEC 2019 "Atmosphere Shader" 슬라이드 원문과 Bandai Namco 개발 블로그 원문을 열지 못해, 수채 필터의 수식·패스 구성은 확인하지 못했습니다.
- 붓 노이즈로 셀 조명 단계를 직접 깨는 기법을 설명한 1차 게임 자료는 찾지 못했습니다(Honkai 3rd 슬라이드도 "Brush style" 이름만 있음).
- Octopath Traveler II Unreal 인터뷰 본문을 열지 못해 틸트시프트·블룸 설정의 1차 기술 자료는 없습니다.

## 질문 2. 모바일 URP에서 화면 공간 필터(쿠와하라, LUT, 블룸, 안개, DoF, 외곽선)의 측정·공표 비용은 얼마이고, 중급 폰에서 안전한 것은?

### Takeaway
Unity가 공식적으로 "모바일 친화"라고 부르는 효과는 **블룸(High Quality Filtering 끔), 색수차, 컬러 그레이딩, 렌즈 왜곡, 비네트**이고, DoF는 Gaussian만 권장합니다. 쿠와하라류는 **모바일 측정치를 어디서도 찾지 못했고**, 픽셀당 수십 탭 + 추가 전체 화면 패스라 중급 폰에서는 저해상도·부분 영역이 아니면 안전하다고 볼 근거가 없습니다. 확인된 수치는 Arm의 사례(블룸 3 ms → 구운 블룸 1 ms 미만, 듀얼 필터 1080p에서 14배)가 거의 전부입니다.

### Cited Findings
- Unity URP 문서: "Post-processing effects can take up a lot of frame time. If you're using URP for mobile devices, these effects are the most "mobile-friendly" by default:" Bloom(High Quality Filtering 비활성), Chromatic Aberration, Color Grading, Lens Distortion, Vignette. "For depth-of field, Unity recommends that you use Gaussian Depth of Field for lower-end devices. For console and desktop platforms, use Bokeh Depth of Field." — [Unity Manual, Post-processing in URP](https://docs.unity.com/en-us/engine/current/manual/post-processing-and-full-screen-effects/urp/integration-with-post-processing) [직접 열람; 현재 버전 페이지]
- Unity URP Bloom 문서(6000.7 페이지): Filter는 "The default is Gaussian for best quality. Dual is a faster alternative for mobile devices. Kawase saves memory and is the fastest option at low resolution." 성능 문제가 있으면 "set this to Dual or Kawase … especially on lower-end hardware", 방식마다 모양이 달라 값을 따로 맞춰야 함. Downscale: "For best performance, set this value to Quarter". Max Iterations(기본 6): 줄이면 "especially on mobile devices with high DPI screens" 성능 향상. High Quality Filtering: 바이큐빅이라 "more resource-intensive", 끄면 "greatly improve performance". Lens Dirt는 저해상도 텍스처 권장 — [Unity Manual, Bloom (6000.7)](https://docs.unity.com/en-us/engine/current/manual/post-processing-and-full-screen-effects/urp/effect-list/bloom) [직접 열람]. 6000.4 Bloom 페이지도 검색 결과에 같은 Dual/Kawase·Quarter 안내가 나왔다 — [Unity 6.4 Bloom](https://docs.unity3d.com/Manual/urp/post-processing-bloom.html) [검색 요약]
- Unity의 성능 설정 문서는 URP 후처리가 여러 패스로 이어지며(한 패스의 출력이 다음 패스 입력) 렌더 타깃을 여러 번 메모리에서 읽어 **타일 기반 GPU에서 느리다**고 하고, 저사양 모바일에서는 Store Actions를 Auto/Discard로, Intermediate Texture를 Auto로 두라고 권한다. 렌더 픽셀 수 감소가 모바일에서 효과가 크다 — [Unity, Configure for better performance in URP](https://docs.unity3d.com/Manual/urp/configure-for-better-performance.html) [검색 요약]
- Unity 6.3의 On-Tile Post-Processing(untethered XR 대상)을 다룬 글에 따르면, 색 조정·톤매핑·비네트 같은 단순 효과만 타일 안에 머물 수 있고 블룸·DoF·모션 블러·색수차는 더 넓은 이미지 접근이 필요해 비싼 경로로 돌아간다 — [gamedev.net, On-tile post processing for mobile XR (2026-05)](https://gamedev.net/news/3668-202605-on-tile-post-processing-for-mobile-xr/), [Unity Discussions](https://discussions.unity.com/t/performant-and-energy-efficient-rendering-with-render-graph-and-on-tile-post-processing-for-untethered-xr-in-unity-6-3/1703007) [검색 요약; Unity 글은 403]
- Arm 블로그(Nordeus Spellsouls 사례): 원래 블룸이 "contributed for 3 ms to total frame rendering time", 블러가 "the most expensive part of the pipeline". 정적 효과를 구운 **텍스처 기반 블룸**(글로시니스 맵 알파에 블룸 맵, 버텍스 셰이더의 시선 정렬 계수로 밝기)은 "less than 1 ms", 캐릭터용 카메라 정면 평면 블룸과 합쳐도 1 ms 미만. 듀얼 필터 블룸은 일반적으로 "14 times performance improvement @ 1080p"이나, 이미 다운스케일한 가우시안을 쓰던 Spellsouls에서는 차이가 "quite limited". 512×512 저해상도 라이트맵으로 4.3 ms 절약, 지형을 1080p 대신 720p로 그려 9.3 ms → 약 5 ms(픽셀 약 55% 감소), 전체 약 10 ms 절약. 기기 모델은 명시되지 않음 — [Arm Community, Post-processing effects on mobile: optimization and alternatives](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/post-processing-effects-on-mobile-optimization-and-alternatives) [직접 열람]
- 저사양 Mali 기기에서 컬러 그레이딩 + 비네트만으로 28 → 22 fps로 떨어졌다는 포럼 보고가 있고, 블룸 비용의 80%가 첫 다운샘플과 마지막 업샘플이라는 포럼 의견이 있다(일화적, 기기·설정 불명) — [Unity Discussions, Unity 6 Mobile Graphics Optimization Tips](https://discussions.unity.com/t/unity-6-mobile-graphics-optimization-tips-and-tricks/1593293), [Unity Discussions, bloom draw calls](https://discussions.unity.com/t/the-urp-post-processing-bloom-has-too-much-draw-calls/767496) [검색 요약]
- Android XR용 Unity 가이드는 후처리가 모바일 XR 하드웨어에서 비싸고 성능 비용 대비 시각적 이득이 작은 경우가 많다고 한다 — [Android Developers, Optimize rendering using URP Asset settings](https://developer.android.com/develop/xr/unity/performance/urp-asset-settings) [검색 요약]
- Honkai 3rd는 모바일 대응으로 반사 1/3 이하 해상도, 블룸 1/8–1/32 다운샘플, DoF 블러 크기 기반 동적 해상도를 썼고, 이미지 공간 외곽선은 "Constant performance"라고 했다(ms 수치 없음) — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]
- 쿠와하라: 모바일 URP 측정치는 검색에서 나오지 않았다. 에셋 스토어의 Kuwahara Filter 에셋은 URP 호환판과 Built-in/HDRP판이 따로 있다. 화면 Sobel 필터 셀 셰이딩이 특정 기기에서만 크게 느려진 포럼 사례가 있다 — [Asset Store, Kuwahara Filter](https://assetstore.unity.com/packages/vfx/shaders/kuwahara-filter-162009), [Asset Store, Kuwahara Filter Built-in/HDRP](https://assetstore.unity.com/packages/vfx/shaders/kuwahara-filter-built-in-hdrp-264691), [Unity Forum, Sobel filter bad performance on specific device](https://forum.unity.com/threads/bad-performance-in-specific-device-using-blit-and-sobel-filter-to-make-cel-shading.1009435/) [검색 요약]
- URP는 OpenGL ES 2.0에서 후처리를 지원하지 않고 Post Processing Stack v2와 호환되지 않는다 — [Unity Manual, Post-processing in URP](https://docs.unity.com/en-us/engine/current/manual/post-processing-and-full-screen-effects/urp/integration-with-post-processing) [직접 열람]

### Inferences
- **안전 등급(추론, 실기기 측정 전 가정):**
  - **사실상 무료**: 컬러 그레이딩 전체(스플릿 토닝, Color Adjustments, 커브, Color Lookup), 비네트, 디더링. URP는 그레이딩 설정을 LUT 하나로 구워 Uber 후처리 패스에서 한 번 샘플한다(일반 지식, 이번에 문서로 재확인하지 않음). 그래서 스플릿 토닝·LUT·그라디언트 맵 느낌을 더해도 픽셀당 비용이 거의 늘지 않습니다. 단 Uber 패스 자체(전체 화면 1회 읽기·쓰기)는 후처리를 하나라도 켜면 생깁니다. 이 테마는 이미 켜 두었으므로 추가 비용이 없습니다.
  - **조건부 안전**: 블룸(Dual 또는 Kawase, Downscale Quarter, Max Iterations 4–5, HQ Filtering 끔), Gaussian DoF(저해상도), 화면 공간 외곽선(깊이+노멀 4방향 ≈ 8–9탭, 이미 사용 중).
  - **위험**: 전체 해상도 쿠와하라(고전 r=3이면 픽셀당 약 64탭; 1080×2400 폰이면 프레임당 약 1.7억 탭), 비등방 쿠와하라(구조 텐서·평활 패스 추가), Bokeh DoF, 전체 해상도 SNN. 이 숫자는 탭 수 산술이고 측정치가 아닙니다.
- 현재 스택(SMAA + 외곽선 + 블룸 + Uber[비네트·스플릿 토닝·그레이딩])에 쿠와하라를 더하면 **전체 화면 패스 1–4개가 추가**됩니다. 타일 GPU에서는 패스마다 렌더 타깃을 메모리에 내보냈다 다시 읽으므로(Unity 문서), 탭 수보다 대역폭이 먼저 문제가 될 가능성이 큽니다. 필요하면 1/2–1/4 해상도로 돌리고, 원경 마스크 영역에만, 외곽선 패스보다 먼저 두는 것이 순서상 맞습니다(외곽선이 필터에 뭉개지지 않게).
- 블룸은 Unity 6000.7 문서 기준 Dual/Kawase 필터 옵션이 있고 6000.4 문서 검색에도 나오므로 6000.6에도 있을 가능성이 높지만, 프로젝트 에디터에서 Bloom 볼륨의 Filter 항목을 직접 확인해야 합니다.
- 프로젝트 예산(삼각형 8만, 정점 10만, 2048² 기준 텍스처 10장)은 후처리 비용을 포함하지 않습니다. 후처리 예산은 따로 정해진 것이 없으므로, 초안 보고에 "후처리 패스 목록과 대상 기기 ms"를 함께 적는 칸이 있으면 비교가 쉬워집니다(제안).

### Gaps
- 쿠와하라·비등방 쿠와하라·SNN·수채 필터의 **모바일 GPU ms 측정치**는 1차·2차 어디에서도 찾지 못했습니다. Kyprianidis 2009 원문 PDF는 404, Blender PR 본문은 403이었습니다.
- URP 블룸·DoF·LUT·Film Grain의 **기기별 ms**(예: Adreno 6xx/7xx, Mali-G7x, Apple A1x)를 Unity가 공표한 자료는 찾지 못했습니다. Arm 블로그의 수치도 기기명이 없습니다.
- Unity 6.3 on-tile 후처리가 XR이 아닌 일반 모바일 URP 카메라에서 쓸 수 있는지, 측정 수치가 무엇인지는 원문(403)을 열지 못해 확인하지 못했습니다.
- URP 높이 안개의 표준 구현 비용, Film Grain·Dithering 비용 공식 수치는 찾지 못했습니다.

## 질문 3. 페인터리 필터가 "싸구려 포토샵 필터"처럼 보이지 않게 하려면 스튜디오는 무엇을 하나 (크기, 고정 카메라에서의 시간 안정성, 일부 층에만 적용, 알베도가 아닌 조명에 적용)

### Takeaway
문서화된 사례는 모두 **필터를 화면 전체에 같은 세기로 걸지 않습니다.** BLUE PROTOCOL은 원경에만 SNN, Tales of Arise는 배경만 수채로 하고 캐릭터·전경은 더 사실적으로 두었으며, 영화·연구 쪽(Puss, Montesdeoca)은 붓 결을 **물체(오브젝트) 공간에 고정**해 시간 안정성과 국소 조절을 얻었습니다. Genshin과 Octopath II는 "멋진 기술"이나 과한 채도·해상도가 스타일을 해친다고 경고했습니다.

### Cited Findings
- BLUE PROTOCOL: 원경 바위에만 SNN 필터, 풀은 멀수록 색 정보를 줄임, 즉 거리별로 정보량을 다르게 함 — [CGWORLD](https://cgworld.jp/feature/202011-cedec2020-bluep.html) [기존 보고서 출처]
- Tales of Arise: 전경 캐릭터·환경은 더 사실적, 배경은 더 수채화답게; 캐릭터는 "mature and real"하면서 일러스트 느낌을 유지해야 했다 — [Bandai Namco EU](https://en.bandainamcoent.eu/tales-of/news/tales-of-arise-tgs-2019), [Wccftech](https://wccftech.com/tales-of-arise-graphics-remakes/) [검색 요약]
- Genshin: "Cool-looking technologies do not necessarily match the style of our game" — [miHoYo](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi) [기존 보고서 출처]
- Octopath Traveler II: 해상도와 채도를 지나치게 올려 도트 그림의 매력을 잃었다는 개발진 발언 보도 — [Siliconera](https://www.siliconera.com/?p=683405) [검색 요약]
- Montesdeoca 2017: 가장자리·종이 효과를 **오브젝트 공간에서 공간적으로 일관되고 국소적으로 조절 가능하게** 합침 — [Eurographics DL, NPAR 2017](https://diglib.eg.org/handle/10.2312/npar2017a02) [검색 요약]
- Puss in Boots: 레퍼런스 공간 stamp map(물체에 붙어 움직이는 붓 도장), 거리별 디테일 조절 — [befores & afters](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish) [기존 보고서 출처]
- Mitchells: 붓 자국은 그림자 밀도를 따르고, "detailed in order to simplify" — [befores & afters](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/) [기존 보고서 출처]
- Blender 컴포지터의 비등방 쿠와하라 가속은 4배 빨라진 대신 정확도가 떨어졌다(속도와 붓 방향 품질의 교환) — [Blender devtalk](https://devtalk.blender.org/t/compositor-new-node-kuwahara-filter/29205) [검색 요약]
- Substance Stylization 필터는 붓 자국을 **구운 조명 안에** 얼마나 넣을지 따로 조절한다(조명과 알베도를 나눠 다루는 장치) — [Adobe](https://helpx.adobe.com/substance-3d-painter/features/effects/filter/stylization-filter.html) [검색 요약]
- TF2 월드 텍스처는 "impressionistic… painterly and maintain a minimum level of visual noise", 스카이박스는 디테일을 줄여 고주파 노이즈를 막음 — [TF2 Paper](https://www.cs.princeton.edu/courses/archive/fall07/cos597B/papers/mitchell-team-fortress.pdf) [기존 보고서 출처]

### Inferences
- **층 나누기(이 프로젝트에서 가장 중요):** 쿠와하라·SNN을 쓴다면 배경을 그린 직후, 캐릭터·VFX·UI를 그리기 전에 필터를 걸면 캐릭터가 뭉개지지 않습니다. URP에서는 테마 로컬 렌더러 기능을 `AfterRenderingOpaques`(배경 불투명 다음)에 두고, 캐릭터가 별도 레이어로 그 뒤에 그려지는지 확인해야 합니다. 다만 캐릭터는 게임(dreamsquad) 쪽 렌더 순서에 달려 있어, 배포 시 게임 렌더러와의 순서 합의가 필요할 수 있습니다(추론, 확인 필요).
- **거리·영역 마스크:** BLUE PROTOCOL처럼 원경(화면 위쪽 구역)에만 필터를 걸고 전투영역(화면 가운데·아래)은 선명하게 둡니다. 고정 카메라라 깊이 대신 화면 Y나 미리 그린 정적 마스크 텍스처로도 충분합니다.
- **크기:** 필터 반경이 텍스처에 칠한 붓 크기보다 작으면 "흐림"으로, 훨씬 크면 "얼룩"으로 읽힙니다. 2k 텍스처의 붓 결이 화면에서 몇 px인지 재서 반경을 그 수준에 맞추는 것이 원칙입니다(추론; 수치 근거 없음).
- **시간 안정성:** 카메라가 고정이고 정적 배경이면 화면 공간 필터도 프레임마다 같은 결과라 깜빡이지 않습니다. 깜빡임은 **움직이는 것**(카운트다운 주인공 오브젝트, 흔들림·깜빡임 반복 프랍, 캐릭터, VFX)의 가장자리에서 생깁니다. 비등방 쿠와하라는 구조 텐서가 작은 변화에도 방향을 바꾸므로 움직이는 물체 위에서 특히 불안정할 가능성이 큽니다. 움직이는 메시를 마스크에서 빼거나, 붓 결을 화면 대신 물체 공간에 두는 것(Puss, Montesdeoca)이 안전합니다.
- **조명에 걸고 알베도에는 걸지 않기:** 포워드 URP에서는 조명 버퍼가 따로 없어서 화면 필터로 "조명에만" 거는 것은 어렵습니다. 대신 셰이더 안에서 밴드 경계(조명 항)에만 붓 노이즈를 넣으면(질문 1 표의 붓 경계) 알베도의 간판 글자·창문 패턴은 그대로 두고 명암 경계만 붓처럼 됩니다. 이것이 "포토샵 필터" 느낌을 피하는 가장 직접적인 방법이지만 공용 셰이더 변경입니다.
- **필터는 마지막 10%:** 위 출처들의 순서는 "칠한 텍스처·램프·색 → 안개 → 선 → 그레이딩"이고, 화면 필터는 원경 정보 줄이기 같은 보조 역할입니다. 이미 칠한 2k 텍스처 위에 쿠와하라를 세게 걸면 붓 결이 두 번 겹쳐 지저분해질 수 있습니다.

### Gaps
- "필터 반경을 텍스처 붓 크기에 맞춘다"는 원칙을 수치로 적은 1차 자료는 찾지 못했습니다.
- 화면 공간 페인터리 필터를 **출시된 모바일 게임**에서 층을 나눠 쓴 1차 기록(어떤 패스 순서인지)은 찾지 못했습니다.
- Kuwahara 계열의 시간적 깜빡임을 정량화한 자료(예: Kyprianidis 2009의 영상 결과 논의)는 원문을 열지 못해 확인하지 못했습니다.

## 질문 4. 고정 카메라·정적 장면에서 매 프레임 계산 대신 미리 구울 수 있는 것은?

### Takeaway
확인된 모바일 사례(Arm/Nordeus)는 **정적 블룸을 텍스처에 구워 3 ms를 1 ms 미만으로** 줄였고, DCC 쪽(Substance Stylization)과 영화(Arcane 매트 페인팅 투사)는 조명·붓 결을 텍스처에 굽거나 그림을 3D에 투사합니다. 이 프로젝트는 카메라가 맵마다(배치·전투·결과 샷, 4:3–21:9) 달라질 수 있으므로, **화면 공간에 굽기보다 텍스처 공간(에셋 2k 텍스처)에 굽는 쪽이 안전**합니다.

### Cited Findings
- Nordeus/Arm: 정적 효과는 굽는다. 블룸 맵을 글로시니스 맵 알파에 넣고 버텍스 셰이더의 시선 정렬 계수로 밝힘("less than 1 ms" vs 원래 3 ms). 캐릭터는 카메라 정면 평면으로 빛 번짐을 흉내. 조명은 저해상도 라이트맵에(4.3 ms 절약), 정적 지형은 낮은 해상도로 그리고 캐릭터는 전체 해상도 유지(9.3 → 약 5 ms). R8에 휘도만 저장해 대역폭 감소 — [Arm Community blog](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/post-processing-effects-on-mobile-optimization-and-alternatives) [직접 열람]
- Substance 3D Painter Stylization: 붓 자국과 구운 조명을 텍스처 레이어에 넣음 — [Adobe](https://helpx.adobe.com/substance-3d-painter/features/effects/filter/stylization-filter.html) [검색 요약]
- Arcane: 3D 세트에 매트 페인팅을 투사 — [80.lv](https://80.lv/articles/arcane-artists-show-how-they-combine-traditional-art-3d-for-backgrounds) [기존 보고서 출처]
- Genshin: 정적 배경에 AO 볼륨을 씀(정적 정보를 미리 계산) — [miHoYo](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi) [기존 보고서 출처]
- 기존 보고서의 결론: 고정 카메라라 선 위치·붓 자국·그림자 모양을 제작 시점에 한 번만 정하면 되고, "새 셰이더 기능보다 정해 두는 장치가 먼저" — [기존 보고서, 셀 셰이딩 카툰 렌더링 레퍼런스](../../reports/셀%20셰이딩%20카툰%20렌더링%20레퍼런스.md) [프로젝트 내부 문서]
- Honkai 3rd는 고정이 아닌 카메라였지만 반사·블룸·DoF 해상도를 낮춰 모바일에 맞췄다(굽기 대신 저해상도) — [Unite Tokyo 2018 崩壊3rd](https://docswell.com/s/UnityJapan/KWLQP5-unite-tokyo-20183rd) [직접 열람]

### Inferences
| 효과 | 굽는 방법 | 굽기 어려운 조건 | 예산 영향 |
|---|---|---|---|
| 조명·AO·바운스·붓 결 | 에셋 2k 텍스처에 칠하거나 굽기(Substance Stylization 식, 또는 Blender 베이크 후 Codex 리페인트). Theme Cel 밴드는 그대로 두고 텍스처는 "칠한 명암"만 약하게 | 해 방향이 테마마다 고정이면 문제없음. 텍스처 명암이 강하면 셀 밴드와 충돌(기존 보고서) | 기존 텍스처 안에서 해결, 0장 추가 |
| 정적 블룸·네온 번짐 | 간판·가로등 둘레에 글로우 카드(가산 반투명 쿼드)나 텍스처 안 번짐을 칠함. 볼륨 블룸은 임계값을 높여 주인공 광원만 | 깜빡이는 네온 반복 연출은 카드 알파 애니메이션으로 처리 가능 | 글로우 아틀라스 1024² 한 장 = ¼장 |
| 원경 정보 줄이기(SNN·쿠와하라 효과) | 원경 에셋 텍스처를 처음부터 단순하게 칠하거나, 오프라인으로 쿠와하라를 건 텍스처를 씀(텍스처 공간) | 화면 공간 굽기(배틀 카메라 렌더 → 필터 → 카메라 투사)는 Arcane 방식이지만 맵마다 샷이 다르고 화면비가 4:3–21:9로 바뀌면 투사가 어긋남 | 0 |
| 거리 안개·대기 원근 | 고정 카메라에서 정적 원경 메시의 거리는 거의 일정 → 정점 색에 안개 색을 굽거나 원경 텍스처를 하늘색 쪽으로 칠함 | 샷마다 카메라 거리가 다르면 오차. 실시간 정점 안개도 거의 무료라 굽는 이득은 작음 | 0 |
| 곡률·모서리 하이라이트, 림 | 곡률 맵 → 텍스처, 또는 버텍스 컬러 | 움직이는 주인공 오브젝트는 굽기 대신 실시간 | 0 |
| 비네트·종이 질감·색 띠 | 볼륨 비네트(무료) + 필요하면 화면 고정 종이 텍스처 1장 | 화면비가 바뀌어도 늘어나지 않게 타일링 | 1024² = ¼장 |
| 틸트시프트 | 원경 텍스처를 흐리게 칠하거나, 화면 위쪽 띠만 저해상도 가우시안 | 전투영역(화면 가운데)의 가독성을 해치면 안 됨 | 0 또는 블러 1패스 |
| 그레이딩·그라디언트 맵 | 외부에서 LUT를 만들어 Color Lookup에 넣음(그레이딩은 원래 LUT로 구워짐) | 없음 | 32³ LUT 한 장(1024×32), 무시할 만한 크기 |

- 굽지 말아야 하는 것: **카운트다운 5초 동안 움직이는 주인공 오브젝트**와 반복 연출 프랍의 조명·그림자, 캐릭터와 겹치는 전투영역의 동적 그림자. 이것들은 Theme Cel 실시간 음영으로 남겨야 합니다.
- 화면 공간 정적 마스크(예: 원경 필터 영역, 종이 질감 세기)는 `ThemeStageKit.MapShots`의 샷마다 카메라가 같을 때만 의미가 있습니다. 샷별 카메라가 다르면 마스크를 화면 Y 기준 절차적 그라디언트로 만들어 어떤 샷에도 맞게 하는 편이 안전합니다(추론).

### Gaps
- 고정 카메라 게임에서 화면 공간 페인터리 결과를 통째로 구워 투사한 **실시간 게임** 1차 사례는 찾지 못했습니다(Arcane은 영상 작품).
- 구운 블룸·글로우 카드 방식과 URP Dual 블룸의 같은 기기 비교 수치는 없습니다. Arm 수치(3 ms → 1 ms 미만)는 Unity 이전 구현 기준이고 기기명도 없습니다.
