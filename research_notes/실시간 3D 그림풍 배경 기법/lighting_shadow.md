# 그림처럼 보이는 실시간 조명·그림자·AO·베이크 기법과 모바일 비용 (Unity URP 중심)

> 범위: 조명·그림자·AO·베이크·국소광·가장자리광·장면 그라디언트·해질녘 설정. 그림자 색 원칙(TF2 따뜻함→차가움, GGXrd Base×Tint), BLUE PROTOCOL의 노멀 무시 점광, Genshin 구역별 안개, Sable 안개·달빛 그림자, 아웃라인은 기존 보고서 `reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`가 다루므로 여기서는 다시 조사하지 않고 필요한 곳에서만 가리킨다.
> 조사일 2026-12-11. 웹 검색 요약만 보고 본문을 열지 못한 출처는 "(검색 요약)"으로 표시했다.

## 1. 출시된 스타일라이즈드 게임은 배경을 어떻게 비추는가 (강연·공식 기술 글 기준)

### Takeaway
1차·준1차 자료로 확인되는 공통점은 세 가지다. (1) 정적 배경의 빛과 그림자는 미리 굽거나(LoL, Hi-Fi RUSH 정적 그림자, Genshin 굽힌 그림자 텍스처, Overwatch Enlighten) 아예 텍스처에 칠한다(LoL, Elsinore). (2) 국소광은 "3D 빛처럼 보이지 않게" 잘라낸 모양의 데칼·쿠키 빛으로 처리하고 그림자를 끈다(Hi-Fi RUSH). (3) AO는 사실적인 SSAO 하나가 아니라 정적 물체용 볼륨·캐릭터용 캡슐·화면 공간 AO를 섞고, 색은 셰이더의 그림자 색으로 통합한다(Genshin, Survival Kids, Hi-Fi RUSH).

### Cited Findings

**League of Legends, Summoner's Rift (Riot 엔지니어링 블로그, 1차): 정적 그림자를 텍스처에 굽는다**
- "Since the main light source does not move, we prebake the shadows of the static meshes into their textures." / "The Summoner's Rift renderer doesn't render dynamic shadows for static geometry." — [Riot, A Trip Down The LoL Graphics Pipeline](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)
- 이유로 "This gives the artists more control over the look of the map"을 든다. 동적 그림자를 드리우는 것은 "minions, towers, and champions"뿐이고, "the shadows for the grass are already part of the static terrain texture"이다. — [Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)
- 캐릭터 그림자는 광원까지 거리를 저장한 뒤 "we blur the shadows to give them a nice soft edge". 전장의 안개는 CPU의 128×128 격자를 512×512 텍스처로 올려 블러한 뒤 화면과 미니맵을 어둡게 한다. — [Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)
- 규모: 예시 장면이 "about 200,000 triangles, with 90,000 of them used for the particles alone", "28 million pixels are rendered by 695 draw calls". — [Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)
- 비교: Dota 2 캐릭터 가이드도 게임 내 조명이 약해 조형 디테일이 사라지므로 "baking - or painting - the light into the color texture"로 보완한다고 쓴다(캐릭터 텍스처 지침). — [Steam Support, Dota 2 Character Texture Guide](https://support.steampowered.com/kb/8700-SJKN-4322/dota-2-character-texture-guide) (검색 요약)

**Hi-Fi RUSH (Tango Gameworks, GDC 2024 "3D Toon Rendering in Hi-Fi RUSH", Kosuke Tanaka·Takashi Komada): 데칼 빛, 정적 그림자 맵, 경량 GI**
- 강연 목차에 deferred toon rendering, toon light, shadows, static shadow map, global illumination, toon face shadow가 있다. — [GDC Vault](https://gdcvault.com/play/1034330/3D-Toon-Rendering-in-Hi) (검색 요약), [GDC schedule](https://schedule.gdconf.com/session/3d-toon-rendering-in-hi-fi-rush/899802)
- 아래는 강연을 중국어로 상세 정리한 GCORES 글(2차)에서 확인한 내용이다. — [GCORES](https://www.gcores.com/articles/182264)
  - 음영은 "一个简单的两色调光影着色模型"(단순한 2톤 모델)이고, 주 방향광은 UE4의 디퍼드 패스가 아니라 포워드 베이스 패스에서 계산한다. 결국 주 광원 2개를 지원해야 했고 디퍼드 방식은 너무 느렸다.
  - **데칼 빛:** "添加一个有着切断式衰减（cutout light attenuation）的贴花光源可以使场景通过3D灯光来照射同时又不看起来像3D。"(잘라낸 감쇠를 가진 데칼 광원을 더하면 3D 조명으로 비추되 3D처럼 보이지 않는다.) 아트 디렉터가 잘라낸 모양 텍스처 7종을 만들었다.
  - "投影到一个贴花体积的一个明显好处是它渲染了相对更小的一片范围，因此有着更好的性能。"(데칼 볼륨에 투사하면 그리는 범위가 작아 성능이 좋다.) 데칼 볼륨은 빛 새는 것도 막는다.
  - "角色光照和环境光照是分离的系统。"(캐릭터 조명과 환경 조명은 분리된 시스템) 포워드 빛·데칼 빛은 캐릭터에 영향을 주지 않는다.
  - "卡通风格的光源无法投射阴影。"(툰 광원은 그림자를 드리우지 않는다, 성능 이유) 야외 그림자는 UE4 표준 캐스케이드 그림자. 그림자 전용 광원은 플레이어·거대 보스·큰 기계 팔에만.
  - 플레이어 그림자와 일부 굽힌 그림자 텍스처는 "风格化的由暗到明的过渡"(양식화된 어둠→밝음 전이)로 그리고, 해칭 선은 드리우는 물체에서 멀어질수록 가늘어진다. NPC는 더 싼 캡슐 그림자를 쓴다. 작거나 높이 나는 캐릭터에는 CPU 레이캐스트로 위치를 찾는 AO 볼륨 데칼을 둔다.
  - **정적 그림자:** 그림자 맵의 첫 단계(광원 시점 깊이 텍스처)만 굽고 깊이 비교는 런타임에 한다. "4X4的PCF"로 가장자리 계단을 줄이고, "即使图中的很小的把手也有单独的静态阴影纹理"(작은 문손잡이도 자기 정적 그림자 텍스처를 가진다). 스트리밍은 프레임당 메모리 한도로 나눠 올린다.
  - **GI:** Lightmass 볼류메트릭 라이트맵을 고쳐 써서 라이트맵 UV가 필요 없다. 아티스트가 GI 볼륨을 창가나 강한 발광체 주변에 놓는다. 방향 없는 GI만 필요해 "球谐纹理…从8减到1"(SH 3D 텍스처 8장→1장). "一次GI烘焙只需要1-2分钟时间"(GI 굽기 1–2분).
  - 이 정리에는 프레임 시간 수치, 그림자 색, 림라이트, 감쇠 곡선 규칙은 없다.

**Genshin Impact (miHoYo, Unite Seoul 2020 "From Mobile to Console", Zhenzhong Yi, 콘솔판 슬라이드): 세 종류 AO, 굽힌 그림자 압축**
- 엔진은 "PC and console ➔ 'console rendering pipeline'", "Android and iOS ➔ 'mobile rendering pipeline'" 두 갈래이고, 모바일이 "primary development platform"이었다. 아래 수치는 콘솔판이다. — [Slideshare, Unity Japan](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- AO: "The game uses 3 different kinds of AO technology" — HBAO(작은 영역 디테일), **AO Volume**("a wide range of AO for static objects", 예: 탁자가 바닥에 드리우는 AO), **Capsule AO**(캐릭터, 뼈대 애니메이션으로 캡슐 갱신). AO는 ½×½ 해상도로 계산해 양방향 업샘플한다. — [Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- 그림자: "Cascaded shadow map + Poisson noise soft shadows", 최대 8캐스케이드, "First 4 cascades are updated with every frame", "All cascades are updated at least once every 8 frames", 픽셀당 11샘플. 반그림자 영역만 마스크(¼×¼)로 골라 "2 – 2.6ms"→"1.3 – 1.7ms". — [Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- 국소광: 클러스터드 디퍼드 "supports 1024 lights in view", "Nearly 100 lights in view can cast real-time shadow". **굽힌 그림자 텍스처를 압축**해 "up to 29.85:1", 2k×2k "from 8MB to 274.4KB", 기본 PS4에서 1k×1k 해제 "about 0.05ms". — [Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- 간접광: "Time of day + dynamic weather means we cannot use baked cubemap" → 반사 프로브를 런타임에 relight·convolve·압축(BC6H). 앰비언트는 "3-band SH", 굽힌 그림자 SH와 국소광 SH를 더한다. 볼류메트릭 안개 "less than 1ms", god ray는 ½×½ 별도 패스. — [Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)

**Survival Kids (Unity 공식 블로그, URP Forward, Unity 6): 3색 그라디언트 그림자, 싼 AO, APV**
- 런타임에 빛 색·세기를 바꾸려고 라이트맵을 쓰지 않았고, 그 대가로 "missing out on some of the lighting detail you would get from baking in bounce lighting". 처음엔 런타임에 라이트 프로브를 갱신하는 자체 시스템을 썼고, Unity 6로 옮기며 APV로 바꿨다. 화질이 "considerably better"였고 성능 비용은 비슷했다. 장면은 주로 태양 하나로 비추고 렌더는 "very close to vanilla URP in Forward mode". — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)
- **그라디언트(색) 그림자:** RenderFeature가 그림자 맵을 월드 공간에서 샘플하고 XZ 평면을 따라 앞을 내다봐 블렌드 값을 구한다(한 방향 PCF). 결과를 "about quarter the size of the screen" 텍스처에 그리고 그림자 색을 **세 가지 색**으로 섞는다. — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)
- **가짜 그림자:** 식생과 지형은 플레이어·물체 주변의 위에서 내려다본 RenderTexture "capsule"로 지형을 어둡게 해 "a very soft shadow effect"를 만든다. — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)
- **AO:** URP 기본 SSAO는 원하는 모양에 큰 반경이 필요해 "a significant chunk of our frame budget (~4ms)"를 먹었다. PostProcessing v2의 MSVAO를 효율적으로 고치고 **자체 그림자 색과 통합**했다. AO는 물체를 땅에 붙이는 데 많이 썼고, 디더 처리한 물체는 깊이 버퍼의 "holes"를 가림으로 읽어서 AO를 꺼야 했다. 후처리는 "just a bit of Tonemapping, Bloom, and Color Correction". (글은 대상 플랫폼을 밝히지 않는다.) — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)

**Elsinore (Golden Glitch, Game Developer 블로그 2015, Valeria Reznitskaya): 칠한 두 장을 그림자 맵으로 섞는다**
- 방마다 거친 3D 모델 위에 2D 페인트오버를 투사하고, 형상은 조명 계산에만 쓴다. "light" 텍스처는 "a painting of how the scene would look if it were completely lit from the primary light source", "shadow" 텍스처는 거의 그늘이고 앰비언트 기미만 있다. Unity 방향광의 그림자 감쇠(`LIGHT_ATTENUATION(i)`)로 두 장을 선형 보간하고 빛 색을 곱한다. 방향광은 게임 시계에 따라 돌고 색이 바뀐다. — [Game Developer](https://gamedeveloper.com/programming/walking-in-a-painting-interior-daytime-lighting-in-elsinore)
- 항상 가려지는 곳은 두 장에 똑같이 칠해 계산된 그림자 경계가 실제보다 부드럽게 보이게 했다. 위에서 오는 약한 두 번째 방향광으로 바닥·물체가 만나는 곳의 부드러운 가림을 흉내 냈다. 창가마다 "non-shadowing point lights that only affect characters"를 뒀다. 비용 수치는 없고, "didn't want to limit our target platforms by using expensive shaders", "By making the textures do the heavy lifting, we can afford to simplify the models"라고 쓴다. — [Game Developer](https://gamedeveloper.com/programming/walking-in-a-painting-interior-daytime-lighting-in-elsinore)

**그 밖의 작품 (자료가 얇음)**
- **Overwatch:** 2025 엔진 아키텍처 발표 자료에 따르면 GI는 Enlighten 미들웨어로, 정적 형상은 굽힌 라이트맵, 동적 물체는 굽힌 프로브를 섞는다. 단점으로 긴 굽기 시간을 들고, Embree CPU 레이트레이싱을 쓴다. — [REAC 2025 Overwatch](https://enginearchitecture.org/downloads/REAC_2025_Overwatch.pdf) (검색 요약, 본문 미확인)
- **TUNIC:** Unity 블로그 요약에 따르면 Andrew Shouldice는 동적 조명과 GI를 썼고, 직교 카메라에서 디퍼드가 지원되지 않아 광원 수를 신중히 제한했다. 빛이 맥동하는 석상 같은 효과는 Shader Forge로 만들었다. — [Unity Blog](https://blog.unity.com/games/smoke-mirrors-and-scrolling-textures-behind-the-scenes-of-tunic) (검색 요약, 본문 404)
- **Sky: Children of the Light:** GDC 2026 "Dynamic Environment Lighting in Sky: Children of the Light"(Oliver Castaneda). 3자 요약에 따르면 게임 충돌 시스템으로 CPU에서 레이트레이싱해 큐브맵을 만들고, 재질·조명·구름·하늘을 처리하는 단순화된 렌더러를 쓴다. "GPU 부담 없이"라는 평가는 요약자의 해석이다. — [gamedev.net](https://gamedev.net/news/994-dynamic-environment-lighting-in-sky-children-of-the-light-gdcrewind-gdc2026/) (검색 요약, 403). 아트 강연 "Art of Sky: Children of the Light"(GDC Summer 2020, Yuichiro Tanabe)는 개요만 확인. — [GDC Vault](https://gdcvault.com/play/1026903/Art-of-Sky-Children-of)
- **Firewatch:** GDC 2015 "The Art of Firewatch"(Jane Ng)에서 소개한 "stylistic fog"는 후처리로, 샘플마다 깊이(이후 거리) 값으로 **그라디언트 텍스처에서 안개 색을 읽는다**. 이를 Unity PostFX v2로 재현한 개발자 블로그(2차)가 출처다. 깊이 버퍼를 쓰므로 MSAA 대신 화면 공간 AA를 권하고, 깊이 기반은 카메라가 돌 때 지형 위 그라디언트가 움직여 거리 기반으로 바꿨다. — [grrava blog](https://grrava.blogspot.com/2018/08)
- **Neople(던전앤파이터) 툰 셰이딩(UE 컷신·홍보 영상, Inven Global 2026-06-18):** 그림자 텍스처를 베이스와 완전히 분리해 부위별로 아티스트가 정한 색을 쓰고, 흑백 AO 텍스처를 조명 계산 중에 더한 뒤 색은 마지막 단계에서 입힌다. "Simply dividing light and dark areas is not enough to erase the feeling of a gradient painted on a 3D model." 행사명은 기사에 없다(NDC인지 미확인). 배경 셰이더는 향후 과제로 남겼다. — [Inven Global](https://labs.invenglobal.com/articles/22927/natural-toon-shading-techniques-from-a-dungeon-fighter-technical-artist-at-neople)

### Inferences
- LoL과 Elsinore는 "광원이 움직이지 않으면 그림자를 칠할 수 있다"는 같은 논리를 쓴다. 고정 카메라·고정 태양인 BGMaster 전투 배경은 이 조건을 LoL보다 더 강하게 만족한다(카메라도 고정).
- Hi-Fi RUSH가 국소광을 "3D처럼 보이지 않게" 하려고 잘라낸 감쇠 텍스처를 쓴 점은, 그림 같은 빛 웅덩이가 물리적 역제곱 감쇠보다 **모양이 정해진 칠**에 가깝다는 근거다. 그림자를 끈 국소광 + 모양 텍스처는 모바일에서도 그대로 옮길 수 있는 조합이다(URP 쿠키·데칼, 2절).
- Genshin·Hi-Fi RUSH·Survival Kids 모두 AO를 한 가지 기법에 맡기지 않는다. 정적 물체는 굽거나 볼륨으로, 움직이는 것은 캡슐·블롭으로 나눴다. 고정 카메라 배경에서 화면 공간 AO는 정적 부분에서 얻는 것이 굽기보다 적다.

### Gaps
- Zelda BotW/TotK, Dragon Quest XI, Octopath Traveler(HD-2D), Ni no Kuni, Sea of Thieves, Fortnite, Monument Valley, Alto, Cookie Run: Kingdom의 **배경 조명 기법을 적은 1차 강연·기술 글은 이번 조사에서 찾지 못했다**. BotW는 CEDEC 2017 필드 레벨 디자인·UI 강연, TotK는 CEDEC 2024 동굴 시스템 강연만 확인되었고 조명 렌더링 강연은 없었다([GameBusiness](https://www.gamebusiness.jp/article/2024/08/23/23419.html)). DQXI·Octopath는 Epic 홍보 인터뷰만 나왔다([Unreal Engine](https://www.unrealengine.com/en-US/spotlights/how-dragon-quest-xi-came-to-life-with-unreal-engine-4), [Unreal Engine](https://www.unrealengine.com/developer-interviews/octopath-traveler-ii-builds-a-bigger-bolder-world-in-its-stunning-hd-2d-style)). Monument Valley는 커뮤니티 재현 셰이더(방향별 평면 색, 광원 없음)만 있었다([ArtStation blog](https://visionvortex.artstation.com/blog/zDar/monument-valley-shader-for-unity-3d)).
- Hi-Fi RUSH 강연 원문(GDC Vault)은 유료라 GCORES 정리에 의존했다. AO 처리 방식 전체와 프레임 비용은 미확인.
- Genshin 수치는 콘솔판이다. 모바일 파이프라인에서 무엇을 껐는지(캐스케이드 수, AO 종류)는 슬라이드에 거의 없다.
- 한국 NDC의 배경 툰 조명·라이트맵 강연은 검색으로 찾지 못했다.

## 2. Unity URP 모바일에서 그림 같은 빛(부드러운 그라디언트, 색 그림자, 구석 AO, 빛 웅덩이)을 싸게 내는 기법과 비용

### Takeaway
Unity 공식 문서의 순서는 분명하다. **굽기 > 라이트 프로브 > 칠한 빛·셰이더 트릭 > 실시간 광원**이고, 실시간 광원 중에서는 방향광 하나가 가장 싸고 그림자 드리우는 점광은 피하라고 한다. 그림 같은 효과는 대부분 "굽거나 칠한 값을 셰이더가 색으로 바꾸는" 형태로 싸게 낼 수 있다. 측정 수치는 드물다. URP SSAO 약 4 ms(Survival Kids), Genshin 콘솔 그림자 1.3–1.7 ms 정도다. 나머지는 문서의 정성 평가다.

### Cited Findings

**공식 우선순위와 광원 종류별 비용 (Android Developers + Arm 기고)**
- "We recommend that baked lighting be your first choice for implementation into a mobile game." "Except for the overhead of the lightmap texture, there aren't any extra performance costs at runtime." 모바일에서는 "it's best to use Baked lights over Mixed". Mixed는 "Expensive", Realtime은 "Very expensive". — [Android Developers, Lighting for mobile games with Unity](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- "Due to their cost, we recommend against dynamic lights in all mobile games." 대안으로 baked lighting, Light Probes, "fake-lighting techniques such as painted lighting textures or shader material effects"를 든다. 방향광은 "the cheapest real-time light", 점광은 "very expensive", 스폿은 원뿔 밖을 컬링해 점광보다 싸다. — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- "Paint light information directly on textures": 그림자 일부를 텍스처에 칠하면 추가 광원 계산과 라이트맵 데이터가 줄어든다. — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- 가짜 그림자: "a 3D mesh, such as a plane or quad, placed under the character, and apply a blurry texture to it", 또는 커스텀 블롭 그림자 셰이더. 그림자 맵 비용은 "proportional to the number of vertices drawn with shadows enabled". — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)

**URP 설정별 비용 (Unity 6 매뉴얼, "Configure for better performance")**
- "Set Additional Lights to Disabled, or Per Vertex if you use the Forward rendering path." 추가 광원 그림자는 끄고, 쓰면 Shadow Atlas Resolution을 낮춘다. — [Unity Manual](https://docs.unity.com/en-us/engine/current/manual/render-pipelines/universal-render-pipeline/introduction/configure-for-better-performance)
- 주광 그림자: Shadow Resolution, Max Distance, Cascade Count를 줄이고 "Disable Soft Shadows, or enable Soft Shadows but reduce Quality." — [Unity Manual](https://docs.unity.com/en-us/engine/current/manual/render-pipelines/universal-render-pipeline/introduction/configure-for-better-performance)
- "Disable Light Cookies if you don't need them, or reduce Cookie Atlas Resolution and Cookie Atlas Format." — 같은 문서
- "Minimize the use of the Decal Renderer Feature, because URP creates an additional render pass to render decals." — 같은 문서
- Depth Priming Mode는 모바일에서 Disabled, Store Actions는 저사양 모바일에서 Auto/Discard. "On lower-end mobile platforms, use the Baked Lit shader for static objects and the Simple Lit shader for dynamic objects." — 같은 문서

**그림자 (Unity 6 매뉴얼, "Shadows optimization", URP)**
- "The **Soft Shadows** property might have a significant performance impact on platforms that use tile-based rendering, such as mobile platforms…" — [Unity Manual](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/shadows-optimization)
- "While high shadow resolution makes shadows more detailed, it also makes the shadows look sharp, which might not suit all artistic styles." Soft Shadows로 낮은 해상도에서 더 좋은 화질을 낼 수 있다. — 같은 문서
- 점광 그림자는 "comparable with rendering shadows from six spot lights. On mobile platforms, this uses a significant amount of the available resources per frame." "Reduce the number of shadow-casting point lights on mobile platforms, or avoid them completely." — 같은 문서
- **"In areas where objects are mostly static, point or spot lights with light cookies can serve as a substitute for lights that cast real-time shadows."** — 같은 문서
- 그림자 전용 단순화 메시: 폴리곤을 줄인 메시를 만들어 Cast Shadows = Shadows Only. — 같은 문서

**AO (URP SSAO 렌더러 피처 레퍼런스, Unity 6 current)**
- Mode: SSAO("faster… noisier") / GTAO("This is the default… slightly slower"). Depth Source: Depth(빠르지만 덜 정확) / Depth Normals(프리패스 필요, 기본값). Normal Quality Low/Medium/High = 1/5/9 샘플. — [Unity Manual, SSAO Renderer Feature reference](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/post-processing-ssao/ssao-renderer-feature-reference)
- Downsample은 "reduces the number of pixels that URP processes by a factor of four". After Opaque는 "faster, particularly on mobile platforms that use tile-based rendering, but less accurate… Surfaces that receive baked occlusion can over-darken, and already lit or emissive surfaces can darken." — 같은 문서
- Radius 기본 0.3(0.01–5), Sample Count 4/8/12, Blur Low(Kawase, 1패스)/Medium(Gaussian, 2패스)/High(Bilateral, 3패스, 기본), Falloff Distance 기본 100, Direct Lighting Strength 기본 0.25. — 같은 문서
- 다른 Unity 문서는 SSAO가 모바일·XR에서 "requires several passes that have a high performance impact on tile-based GPUs"라 성능이 나쁠 수 있다고 하고, URP 17 문서는 "Performance impact: High"로 표기한다. — [Unity Manual, untethered device optimization](https://docs.unity.com/en-us/engine/6000.6/manual/xr/graphics/untethered-device-optimization), [URP 17 SSAO](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.0/manual/post-processing-ssao.html) (검색 요약)
- 실측: Survival Kids는 URP SSAO가 원하는 반경에서 "~4ms"를 먹어 버리고 MSVAO로 바꿨다. — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)

**데칼 (빛 웅덩이·접지 그림자 용도, URP Decal Renderer Feature)**
- "Screen space decals are recommended for mobile platforms that use tile-based rendering, because URP doesn't create a DepthNormal prepass unless you enable Use Rendering Layers." 노멀 재구성은 Low/Medium/High = 깊이 샘플 1/3/5. Max Draw Distance로 거리를 제한한다. — [Unity Manual, Decal Renderer Feature reference](https://docs.unity3d.com/Manual/urp/renderer-feature-decal-reference.html) (검색 요약)

**앰비언트·하늘 채움색**
- Lighting 창의 Environment Lighting Source = Gradient는 "Choose separate colors for ambient light from the sky, horizon and ground, and blend smoothly between them." Skybox(기본값)·Color 단색도 있다. — [Unity Manual, Lighting window](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting-reference/lighting-window) (검색 요약)

**기법 카탈로그 (보이는 효과 · 구현 · 모바일 비용 · 근거)**

| 기법 | 보이는 효과 | 구현 | 모바일 비용(근거) | 쓰인 곳 |
|---|---|---|---|---|
| 정적 그림자를 텍스처·라이트맵에 굽기 | 아티스트가 고른 그림자 모양, 실시간 그림자 경계의 떨림 없음 | 라이트맵 굽기 또는 알베도에 칠하기 | 런타임 추가 비용 없음, 텍스처 메모리만([Android](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)) | LoL([Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)) |
| 정적 그림자 깊이 맵 굽기 + 런타임 비교 | 작은 물체까지 선명한 굽힌 그림자, PCF로 부드럽게 | 광원 시점 깊이를 굽고 4×4 PCF | 그림자 패스 렌더 생략, 텍스처 스트리밍 필요 | Hi-Fi RUSH([GCORES](https://www.gcores.com/articles/182264)) |
| 칠한 "밝은 그림/그늘 그림"을 그림자 맵으로 섞기 | 그림 그대로의 빛·그늘, 경계를 칠로 조절 | 2장 페인트오버 lerp(그림자 감쇠) × 빛 색 | 텍스처 2배, 셰이더는 lerp 하나 | Elsinore([Game Developer](https://gamedeveloper.com/programming/walking-in-a-painting-interior-daytime-lighting-in-elsinore)) |
| 3색 그라디언트 그림자 | 그림자 안쪽이 색으로 변함(검정이 아님) | 그림자 맵을 ¼ 화면 텍스처로 필터, 3색 블렌드 | 렌더 피처 1패스(¼ 해상도) | Survival Kids([Unity](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)) |
| 잘라낸 감쇠 데칼 빛 | 모양이 정해진 빛 웅덩이, 3D 빛 같지 않음 | 데칼 볼륨 + 쿠키형 감쇠 텍스처(7종) | 볼륨 범위만 그림, 그림자 없음 | Hi-Fi RUSH([GCORES](https://www.gcores.com/articles/182264)) |
| 쿠키 점광·스폿 | 창살·갓 모양 빛, 정적 장면에서 그림자 대체 | URP Light Cookie | 쿠키 아틀라스 메모리([Unity](https://docs.unity.com/en-us/engine/current/manual/render-pipelines/universal-render-pipeline/introduction/configure-for-better-performance)) | Unity 권고([Unity](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/shadows-optimization)) |
| 블롭 그림자·캡슐 그림자·AO 데칼 | 물체 아래 부드러운 접지 | 흐린 텍스처 쿼드, 캡슐, 레이캐스트 데칼 | 쿼드 1장 수준([Android](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)) | Hi-Fi RUSH NPC([GCORES](https://www.gcores.com/articles/182264)), Survival Kids 지형([Unity](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)) |
| 정적 물체 AO 볼륨 | 탁자 밑, 벽 구석의 넓은 어둠 | 물체마다 AO 볼륨 | ½ 해상도(콘솔 수치) | Genshin([Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)) |
| 화면 공간 AO(SSAO/GTAO/MSVAO) | 구석 어둠, 접지 | URP SSAO 피처 / 자체 MSVAO | URP SSAO ~4 ms(Survival Kids), 타일 GPU에서 비쌈([Unity](https://docs.unity.com/en-us/engine/6000.6/manual/xr/graphics/untethered-device-optimization)) | Survival Kids, Genshin HBAO |
| 경량 GI 볼륨·APV | 창가·발광체 주변 색 번짐 | 방향 없는 SH 볼륨(Hi-Fi RUSH), URP APV | APV는 원래 픽셀당이라 모바일 부적합, 이후 정점당 옵션([Unity roadmap](https://activation.unity3d.com/roadmap/1972-adaptive-probe-volumes-apv-per-vertex-quality), 검색 요약) | Hi-Fi RUSH, Survival Kids |
| 거리 그라디언트 안개 | 거리마다 다른 색 공기층 | 깊이/거리로 그라디언트 텍스처 조회 | 풀스크린 1패스, 깊이 텍스처 필요 | Firewatch([grrava](https://grrava.blogspot.com/2018/08)) |
| 3색 그라디언트 앰비언트 | 위는 하늘색, 아래는 땅 반사색 | Lighting > Environment > Gradient | 사실상 무료(SH 상수) | Unity 기능([Unity](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting-reference/lighting-window)) |

**해질녘·따뜻함/차가움 대비 (아트 원칙 쪽 자료)**
- 애니풍 UE5 장면 분석(Yan Ru, 80.lv 2025): 1:1 따뜻함:차가움은 "uninteresting", 7:3이나 8:2를 쓰고 "A ratio of 9:1 or lower is a very artistic choice". 밤 장면에서 "The warm yellow lights are focused on the starting and ending points of the action route." 그림자는 하늘빛 파랑이며 애니에서는 채도·명도를 실제보다 "strengthened"한다. "almost no deep black ever appears in anime". 하늘빛 새기(skylight leaking)는 "only suitable for minor dark area correction". 블룸은 "blur the picture, weaken the hard lines and shapes"에 쓴다. — [80.lv](https://80.lv/articles/anime-art-analysis-how-to-create-vibrant-scenes-in-unreal-engine-5)
- CGWORLD 비주얼 디벨롭먼트 연재(검색 요약): 석양 빛은 전체가 어두워지고 빛 닿는 곳이 빛나며 "キャストシャドウは長く、明暗のコントラストは高い". — [CGWORLD](https://cgworld.jp/regular/201808-yorikoito-19-2.html) (검색 요약, 본문 미확인)
- Elsinore는 시계에 따라 도는 방향광의 색을 두 장 칠한 텍스처에 곱해 시간대를 표현했다. — [Game Developer](https://gamedeveloper.com/programming/walking-in-a-painting-interior-daytime-lighting-in-elsinore)

### Inferences
- **현재 BGMaster 설정(실시간 태양 + 소프트 그림자 + 점광 약 17개)은 Unity 문서가 모바일에서 가장 먼저 줄이라고 하는 항목 세 가지(소프트 그림자, 추가 광원, 점광)를 모두 쓴다.** 카메라와 배경이 고정이므로, 점광 17개를 (a) 라이트맵이나 칠한 텍스처로 굽고 (b) 빛 웅덩이는 쿠키·데칼·가산 카드로, (c) 램프 자체는 발광 텍스처 + 블룸으로 바꾸는 쪽이 문서 권고와 Hi-Fi RUSH 사례에 맞는다. 점광 그림자를 쓰고 있다면 그것부터 끄는 게 가장 크다(점광 1개 = 스폿 6개 비용).
- 공용 Theme Cel 셰이더 하나라는 제약에서 가장 싼 "그림 같은 빛" 조합은 **입력값을 굽고, 색 변환은 셰이더 상수로 하는 구조**로 보인다. 굽힌 빛 세기를 밴드 임계값에 넣고, 그림자 쪽 색은 shade/mid/sun 색으로 바꾸고, AO는 어둡게 하지 않고 그림자 색 쪽으로 밀어 준다. Survival Kids(AO를 그림자 색과 통합)와 Neople(흑백 AO를 조명 계산에 더하고 색은 마지막에)이 같은 방향이다.
- 3색 Gradient 앰비언트(하늘=차가운 파랑, 지평=보라·주황, 땅=따뜻한 반사)는 해질녘의 따뜻함/차가움 대비를 거의 비용 없이 깔아 준다. 따뜻한 쪽은 태양·창 빛 웅덩이가, 차가운 쪽은 그림자·하늘 채움이 맡게 하고, Yan Ru의 8:2 비율과 "행동 경로의 시작과 끝에 따뜻한 빛"은 전투영역 가장자리에 빛 웅덩이를 몰아 두는 배치 지침으로 쓸 수 있다.
- 높이 그라디언트(지면 근처는 어둡고 차갑게, 위는 밝게)는 셰이더에서 월드 Y로 계산하는 ALU 몇 개라 텍스처 예산을 쓰지 않는다. 다만 출시작 출처는 찾지 못했다(Gaps).

### Gaps
- URP Forward+에서 점광 개수에 따른 모바일 프레임 비용, Forward+의 가시 광원 상한(모바일) 수치는 열어 본 문서에 없었다.
- URP Light Cookie의 점광 쿠키(큐브) 비용, 데칼 개수당 비용의 실측치는 없다. Unity 문서는 정성 평가뿐이다.
- "가산 라이트 카드(additive light card)"로 창·가로등 빛 웅덩이를 내는 출시작 사례의 1차 출처는 찾지 못했다.
- 곡률 기반 가장자리 하이라이트·환경용 림라이트를 모바일 배경에 쓴 1차 출처를 찾지 못했다. 확인된 것은 캐릭터용(Riot 스킨 셰이더의 Fresnel, Neople의 Metallic 채널 림, 기존 보고서의 Puss·TMNT 규칙)뿐이다. Overwatch 풍 "baked details"는 학생 브레이크다운(검색 요약)이라 근거가 약하다([80.lv](https://80.lv/articles/henric-montelius-overwatch-style-visuals-with-ue4/)).
- 높이 그라디언트 조명·안개를 쓴 출시작의 1차 자료는 없다(거리 그라디언트는 Firewatch 2차 자료).

## 3. 고정 카메라·정적 장면에서 굽기가 주는 것과 실시간 광원의 차이, URP의 함정

### Takeaway
고정 카메라에 움직이는 것이 몇 개뿐인 장면은 Unity 문서가 말하는 굽기의 이상적 조건이다. 굽으면 바운스 색, 부드러운 그림자, AO, 점광 빛 웅덩이를 런타임 비용 없이(텍스처 메모리만) 얻는다. 대가는 라이트맵 텍스처 예산, 셀 밴딩과 충돌할 수 있는 사실적 그라디언트, 움직이는 소품과의 어긋남이다. 마지막 문제는 Light Probe/APV와 블롭 그림자로 메운다. URP에서는 Lighting Mode, 방향성 라이트맵(메모리 2배), 혼합 광원 4개 겹침 한도, After Opaque AO 과다 어두움, 커스텀 셰이더의 GI 처리가 함정이다.

### Cited Findings

**굽기로 얻는 것**
- 굽힌 조명은 "Baked Global Illumination"을 포함해 "indirect light that has bounced off other static objects"까지 라이트맵에 담는다. "The rendering cost of a lightmap texture is always much cheaper than dynamic lighting." — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- 굽힌 빛은 런타임에 바꿀 수 없고 "Dynamic shadows can't be created with baked light. This might look odd with dynamic or moving objects." — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- 움직이는 물체는 Light Probe로: "Lighting dynamic objects with Light Probes is less expensive than real-time lights." Armies 데모는 군중에 프로브를 쓰고 Cast Shadows 끔(블롭 그림자), Receive Shadows 끔("the Scene is baked and there are no real-time shadows"). — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- LoL은 정적 형상의 그림자를 굽는 이유로 아티스트의 통제를 들었다. — [Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)

**라이트맵 크기·해상도 (Android Developers, Armies 데모 수치)**
- Armies 데모는 1024×1024 라이트맵 7장을 썼다. Lightmap Resolution을 15→12로 낮추자 7장→4장. "We recommend that you start with a low Lightmap Resolution. Use an initial setting between 5 and 10". — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- 물체별 Scale In Lightmap으로 텍셀을 줄인다. 텍셀을 쓰지 말 곳: 플레이어가 안 보는 면, 빛 변화가 적은 면(그늘 속, 광원 하나), 작거나 얇은 물체. — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)
- Directional 모드 라이트맵은 텍스처 2장이라 "requires about twice as much video memory"이고 굽기도 느려진다. Non-directional은 1장이라 메모리·셰이더 해석이 싸지만 화질이 떨어진다. 라이트맵별로 모드를 정할 수 없다. 압축은 Low/Normal/High 단계. — [Unity Manual, Lightmaps reference](https://docs.unity3d.com/Manual/Lightmaps-reference.html), [Directional Mode](https://docs.unity3d.com/Manual/LightmappingDirectional.html) (검색 요약)

**Lighting Mode 선택 (Unity 6.6 매뉴얼)**
- "Subtractive mode renders simple lighting and low-fidelity shadows, but has a low performance impact. You can use this mode for low-end hardware, simple scenes with few lights, **or stylized art such as cel shading**." — [Unity Manual, Lighting Mode](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting-light-sources/components/configuring/lighting-mode/lighting-mode)
- Subtractive에서는 실시간·굽힌 그림자가 잘 섞이지 않을 수 있어 Lighting 창의 **Realtime Shadow Color**로 맞춘다. Baked Indirect는 "realistic lighting and realtime shadows", Shadowmask는 Distance Shadowmask보다 실시간 그림자가 적고 부담이 작으며, Distance Shadowmask가 가장 비싸다. — 같은 문서
- "On medium and lower tier mobile platforms, the Shadowmask mode might be a good choice from a performance perspective." 다만 "Maximum four lights can have an overlap in a Shadowmask since it uses four channels (r,g,b,a). If an area has more than four overlapping mixed lights, Unity switches additional lights from mixed to baked mode." — [Unity Manual, Shadows optimization](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/shadows-optimization)
- 정적 오브젝트는 Static을 켜야 굽기에 들어가고, Batching Static이 켜진 물체는 움직이거나 애니메이션할 수 없다. — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity)

**Light Probe와 APV (URP, Unity 6.6)**
- APV는 "Unity samples surrounding probes per-pixel rather than per GameObject… fewer seams between adjacent GameObjects". 프로브를 자동 배치하고, 4×4×4 = 64개 프로브의 "brick", 기본 간격 1/3/9/27 m, 픽셀마다 가장 가까운 8개를 샘플한다. Lighting Scenario로 굽기 결과를 런타임에 바꾸거나 섞고, sky occlusion으로 하늘빛을 런타임에 갱신한다. — [Unity Manual, Introduction to APV](https://docs.unity.com/en-us/engine/6000.6/manual/lighting-overview/lighting/probevolumes/concept.md)
- 한계: 프로브 위치를 직접 조정할 수 없어 벽이나 조명 경계에 맞추지 못할 수 있고, Light Probe Group을 APV로 바꿀 수 없다. 형상을 옮기면 시나리오끼리 데이터를 공유·블렌드할 수 없다. — 같은 문서
- Unity 로드맵: APV는 원래 픽셀당 간접광만 지원해 "This may be unsuitable for a range of mobile devices"였고, 정점당 품질 옵션이 나왔다(출시 표시). — [Unity roadmap](https://activation.unity3d.com/roadmap/1972-adaptive-probe-volumes-apv-per-vertex-quality) (검색 요약)
- Survival Kids는 런타임 조명 변경을 위해 라이트맵 대신 APV를 택했고 바운스 디테일을 일부 잃었다. — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)

**SSAO와 굽힌 가림의 충돌**
- After Opaque를 켜면 "Surfaces that receive baked occlusion can over-darken". Depth만 쓰는 소스도 굽힌 가림과 실시간 가림이 겹쳐 과하게 어두워질 수 있다는 설명이 이전 문서에 있다. — [Unity Manual, SSAO reference](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/post-processing-ssao/ssao-renderer-feature-reference), [URP 17 SSAO](https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.0/manual/post-processing-ssao.html) (검색 요약)

### Inferences
- **BGMaster에 맞는 구성 후보(추론):** (1) 태양은 Mixed + Subtractive 또는 Baked Indirect로 두고 정적 세계의 그림자·바운스·AO는 굽는다. Unity 문서가 Subtractive를 셀 셰이딩용으로 직접 꼽는다. (2) 점광 17개는 Baked로 바꿔 빛 웅덩이를 라이트맵에 넣고, 실시간 광원 수를 0–1개로 줄인다. (3) 전철·배 같은 움직이는 주인공 메시와 반복 연출 소품은 Light Probe(또는 APV 정점당)와 블롭·데칼 그림자로 붙인다. 전투 캐릭터는 게임 쪽 조명을 따르므로 Realtime Shadow Color를 그림자 색과 맞춰야 한다.
- **텍스처 예산 계산(추론):** 2048² 라이트맵 1장 = 예산 10장 중 1장, Directional이면 2장. 샷 안의 정밀 구역 표면이 약 3,000 m²라고 가정하면, 2048² 한 장(포장 효율 약 80 %)으로 m당 약 30 텍셀(Lightmap Resolution ≈ 30)이 나온다. 샷 밖 실루엣 구역은 Scale In Lightmap 0.1–0.2로 두면 같은 장에 들어간다. Non-directional이 셀 셰이딩에 충분할 가능성이 높다(방향 정보는 실시간 태양 밴드가 맡음).
- **셀 밴딩과의 충돌(추론):** 라이트맵은 사실적인 연속 그라디언트를 낸다. 그대로 곱하면 "clean CG" 느낌이 다시 생긴다. 셰이더가 라이트맵 휘도를 밴드 함수에 넣어 양자화하거나, 그림자 색 보간 계수로만 쓰면 Elsinore·Survival Kids처럼 "값은 굽고 색은 칠한다"가 된다. 반대로 바운스·AO만 굽고 직사광 밴드는 실시간 태양이 맡는 Baked Indirect 구성도 가능하다.
- **커스텀 셰이더 주의(추론):** Theme Cel이 URP Lit이 아니라면 라이트맵·프로브 샘플링(`LIGHTMAP_ON` 등 키워드, GI 샘플 함수)을 직접 넣어야 한다. 기존 보고서가 안개를 커스텀 셰이더가 직접 적용해야 한다고 적은 것과 같은 성질의 문제다. 이 부분은 URP 소스로 확인해야 한다(아래 Gaps).
- 반복 연출(깜빡이는 창, 흔들리는 간판)의 빛 변화는 라이트맵에 넣을 수 없다. 발광 텍스처의 세기 애니메이션 + 그 앞의 가산 카드나 데칼 빛으로 표현하면 굽힌 배경을 건드리지 않는다.

### Gaps
- URP 커스텀 HLSL 셰이더에서 라이트맵·APV를 샘플하는 정확한 키워드와 함수명(Unity 6.6 기준)은 이번에 소스를 열어 확인하지 않았다.
- Unity Lighting 창의 굽기 AO(Ambient Occlusion, Max Distance, Indirect/Direct Contribution) 설정이 Unity 6.6에서도 같은지 문서로 확인하지 못했다.
- 라이트맵 압축 단계별 실제 메모리 수치, 모바일에서 라이트맵 샘플 비용의 실측치는 찾지 못했다. 압축 포맷은 게임 쪽이 정하므로(CLAUDE.md) BGMaster가 정할 범위도 아니다.
- 고정 카메라 배경에서 "굽기 vs 실시간"을 기기에서 비교 측정한 공개 자료는 찾지 못했다.

## 4. 셀 셰이딩 게임은 AO·접지 어둠을 사실적 AO처럼 보이지 않게 어떻게 처리하는가

### Takeaway
확인된 사례는 AO를 "검게 칠하는 층"이 아니라 **조명 계산에 넣는 입력값**으로 다룬다. 결과 색은 셰이더의 그림자 색이 정한다(Survival Kids: AO를 그림자 색과 통합, Neople: 흑백 AO를 조명 계산 중에 더하고 색은 마지막에, GGXrd: 정점색으로 그림자 임계값을 옮김, 기존 보고서). 넓은 접지 어둠은 볼륨·캡슐·블롭으로 모양을 정해 그리고(Genshin, Hi-Fi RUSH, LoL), 화면 공간 AO는 비싸거나 아티팩트가 있어 줄이거나 바꿔 쓴다.

### Cited Findings
- Survival Kids: MSVAO를 고쳐 "integrate their shadow color", AO로 물체를 땅에 붙이되 디더 물체에서는 끈다. URP SSAO는 반경을 키우면 ~4 ms. — [Unity Blog](https://unity.com/en/blog/graphics-and-rendering-tips-from-survival-kids)
- Neople: "Black-and-white AO textures are added during light calculation, and color is applied in the final stage." 그림자 영역은 "unique colors specified by the artist rather than achromatic tones". — [Inven Global](https://labs.invenglobal.com/articles/22927/natural-toon-shading-techniques-from-a-dungeon-fighter-technical-artist-at-neople)
- Genshin: HBAO(작은 디테일) + AO Volume(정적 물체의 넓은 AO) + Capsule AO(캐릭터), ½ 해상도. — [Slideshare](https://www.slideshare.net/UnityTechnologiesJapan/210617-unity-dojo20211mihoyozhenzhongyi)
- Hi-Fi RUSH: NPC는 캡슐 그림자("blotchy" 모양도 카툰 스타일이라 수용), 작거나 높이 나는 캐릭터는 레이캐스트로 놓는 AO 볼륨 데칼, 일부 굽힌 그림자는 어둠→밝음 해칭 전이로 칠한다. — [GCORES](https://www.gcores.com/articles/182264)
- LoL: 풀 그림자는 지형 텍스처에 칠해져 있고, 캐릭터 그림자는 블러로 부드러운 가장자리. — [Riot](https://www.riotgames.com/en/news/trip-down-lol-graphics-pipeline)
- Elsinore: 늘 가려지는 곳은 두 장에 같게 칠하고, 위쪽 약한 방향광으로 바닥과 물체가 만나는 부드러운 가림을 흉내 낸다(AO 대체). — [Game Developer](https://gamedeveloper.com/programming/walking-in-a-painting-interior-daytime-lighting-in-elsinore)
- Unity 권고: 블롭 그림자 쿼드, 그리고 정적 영역에서는 쿠키 광원이 실시간 그림자를 대신할 수 있다. — [Android Developers](https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity), [Unity Manual](https://docs.unity.com/en-us/engine/current/manual/lighting-overview/lighting/shadows-in-urp/shadows-optimization)
- 기존 보고서에 정리된 관련 사실(다시 조사하지 않음): GGXrd는 정점색으로 그림자 임계값을 옮겨 구석의 그늘을 미리 정하고, BLUE PROTOCOL은 툰 물체의 자기 그림자를 지웠으며, Genshin은 정적 배경 AO 볼륨을 쓴다. — `reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`

### Inferences
- **"사실적 AO처럼 보이지 않게" 하는 공통 장치는 두 가지다.** 하나는 AO 값을 밴드 임계값이나 그림자 색 보간에 넣어 **단계로 끊는 것**이다. 다른 하나는 어둠의 모양을 볼륨·블롭·칠로 **아티스트가 정하는 것**이다. 회색으로 곱한 SSAO 고리는 둘 다 아니라서 "CG"로 읽힌다.
- BGMaster 정적 배경에는 (1) 라이트맵이나 텍스처 AO를 굽고, (2) Theme Cel에서 AO를 그림자 단계로 밀어 shade 색으로 바뀌게 하고, (3) 움직이는 주인공 메시·소품만 블롭/데칼 접지 그림자를 다는 조합이 Survival Kids·Genshin 구조를 가장 싸게 옮긴 것이다. 화면 공간 SSAO는 꺼도 정적 부분에서 잃는 게 거의 없다.
- 정점색 AO는 정점 예산(10만)과 Tripo 소품의 불규칙 토폴로지 때문에 해상도가 고르지 않을 수 있다. 2k 칠한 텍스처를 이미 쓰므로 굽힌 AO를 텍스처(라이트맵이나 알베도 칠)에 두는 편이 안정적이다. 출처는 없는 추론이다.

### Gaps
- 정점색 AO를 환경에 쓴 셀 셰이딩 출시작의 1차 출처는 찾지 못했다(GGXrd는 캐릭터 중심, 기존 보고서).
- "AO를 밴드로 양자화"한 구체적 셰이더 공식이나 임계값을 공개한 출시작 자료는 없다. Survival Kids도 "integrate shadow color"까지만 적었다.
- Hi-Fi RUSH의 환경 AO 처리 전체(강연 원문)는 유료 GDC Vault에 있어 확인하지 못했다.
