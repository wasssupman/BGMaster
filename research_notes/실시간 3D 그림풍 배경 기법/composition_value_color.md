# 배경 화가의 구성·명암·색 원리와 실시간 3D 이식 (고정 하이앵글 일러스트 배경 중심)

> 표기: **[열람]** = 페이지를 직접 열어 본문에서 확인. **[검색 발췌]** = 검색 결과의 발췌문으로만 확인(본문을 열지 못했거나 열었을 때 그 부분이 없었음). 신뢰도가 낮으니 보고서에서는 그렇게 다뤄야 함. **[이전 보고서]** = `/Users/sy/dev/BGMaster/reports/셀 셰이딩 카툰 렌더링 레퍼런스.md`에서 이미 확인된 출처(이번에 다시 조사하지 않음).
> 조사 범위 메모: 셀 셰이딩 그림자 색·외곽선·칠한 디테일·국소광은 이전 보고서가 다루므로, 여기서는 화면 전체의 구성(명암 덩어리, 초점, 색 온도 설계, 디테일 기울기, 공기 원근)과 그것을 3D에서 되살리는 방법에 집중함.

## 1. 배경 화가는 어떤 구체적 구성·명암·색 규칙을 쓰는가

### Takeaway
열어 본 1차·교육 자료가 일관되게 말하는 핵심은 "명암을 적은 수의 큰 덩어리로 묶고, 대비는 보여 줄 곳에만 쓰고, 덜 중요한 곳은 비슷한 명암끼리 합친다"는 것임. 다만 "명암 덩어리 몇 개", "빛:그늘 면적 비율", "그림자 색상 이동 몇 도" 같은 **수치 규칙은 열어 본 어떤 1차 자료에도 없었음**(아래 Gaps). 수치는 권고나 시험값으로만 다뤄야 함.

### Cited Findings

**명암 덩어리(value massing / grouping)**
- James Gurney: "The reason value massing is so important is that a simple tonal design has much more impact." / "You can tell at a glance what's going on, and it reads from across the room or when reduced to a tiny size." [열람] — [Gurney Journey, "Why Should I Mass Values?" (2019-12-17)](https://gurneyjourney.blogspot.com/2019/12/why-should-i-mass-values.html?m=0)
- 같은 글: "The parts of the scene that are less important can be relegated to the light-on-light mass or the dark-on-dark mass." / "The parts that you want the viewer to notice are highly contrasting." Dagnan-Bouveret 그림 예시에서 "the people dressed in dark clothes join together to make a simple shape", 흰 웨딩드레스가 식탁보와 뒤 인물들로 이어져 하나의 밝은 덩어리를 이룬다고 설명. 덩어리 개수나 비율 수치는 없음. [열람] — [Gurney Journey 2019](https://gurneyjourney.blogspot.com/2019/12/why-should-i-mass-values.html?m=0)
- 디자인 원리 교재: "shapes of similar or the same value will visually group regardless of their position to each other", 맞닿은 비슷한 명암 형태는 하나의 덩어리(mass)가 되고, "A unified composition is easily achieved since the viewer need only visually digest two groupings and one shape." 명암 구성을 high key(대부분 밝음)·low key(대부분 어두움)·middle key·high contrast(극단적 밝음·어둠이 상당량씩) 네 가지로 분류. 빛:어둠 비율 수치는 주지 않음. [열람] — [GVSU, Design Principles: Value Structure](https://faculty.gvsu.edu/KEISTERD/design_principles_art/value_structure.html)
- Sessions College: "We actually need only a few values in order to make sense of an image." 예시는 모든 그림자를 한 명암으로 압축. "Blend similar values in less important areas of the composition and boost the contrast in your focal points." / "With an effective value structure, we can show the viewer at a glance exactly what is and what isn't important." 밝고 대비 낮은 곳은 멀게, 어둡고 대비 높은 곳은 가깝게 읽힘. 점검법으로 흑백 변환, Photoshop posterize, 눈 가늘게 뜨기(squint)를 제시. [열람] — [Sessions College, Looking at Light: Value Structures](https://sessions.edu/notes-on-design/looking-at-light-value-structures)
- Marco Bucci(10 Minutes to Better Painting 6화): 먼저 빛 형태와 그림자 형태를 찾고 그 다음에 명암을 배정하며, 복잡한 형태라도 "평균 빛(average light)과 평균 그림자(average shadow)" 둘로 읽힐 수 있다는 취지. [검색 발췌, 자막 페이지] — [VoiceTube 자막](https://voicetube.com/videos/186947); Proko 강의 페이지는 요약 문장만 공개("The main thing we need to get right when painting is values… Here is my own basic system for simplifying the values") [열람] — [Proko, Value Control](https://www.proko.com/course-lesson/value-control)
- Proko 명암 그룹 과제: 빛 계열과 그림자 계열을 먼저 분명히 나누고, 큰 빛·그늘 영역("oceans"), 반대 계열의 중간 형태("lakes"), 이어 주는 중간톤("rivers")으로 묶는 방식. [검색 발췌] — [Proko, Designing Value Groups](https://www.proko.com/course-lesson/project-designing-value-groups/comments)

**빛 계열과 그림자 계열의 분리 (한 물체 vs 화면 전체)**
- Gurney: 한 물체 안에서는 "the darkest values on the lit side of a given object are almost always lighter than the lightest values of the same object in shadow." 조건은 "a fairly constant local color and a fairly matte surface", 강한 광원(햇빛 등). "It would not apply to something patterned, glossy, or highly reflective." 화면 전체에서는 "a black object lit by direct sunlight can often be lighter than a white object in shadow"지만 "only holds true under ideal conditions"(구름 없는 하늘, 그림자에 반사광이 많지 않을 때). "the first rule applies to one object at a time and the second rule applies to the whole picture." [열람] — [Gurney Journey, "Question about Lights and Darks" (2015-10)](https://gurneyjourney.blogspot.com/2015/10/question-about-lights-and-darks.html)

**공기 원근(atmospheric / aerial perspective)**
- 교육 자료들의 공통 서술: 멀어질수록 명암이 밝아지고 대비가 줄며, 색은 대기색(대개 푸른색) 쪽으로 차가워지고 채도가 낮아지며, 가장자리가 부드러워지고 디테일이 줄어듦. 실제로 선명해 보여도 지평선을 부드럽게 하면 더 멀어 보인다는 팁. [검색 발췌] — [Draw Paint Academy, Atmospheric Perspective](https://drawpaintacademy.com/atmospheric-perspective/), [LibreTexts, Understanding Atmospheric Perspective](https://human.libretexts.org/Courses/Coalinga_College/Drawing_Perspectives/05%3A_Atmospheric_Perspective/5.04%3A_Understanding_Atmospheric_Perspective)
- Gurney가 학생들에게 "to achieve a 'perfect' level of atmospheric perspective, they must overshoot the goal"(먼 곳을 생각보다 더 밝고 차갑고 탁하게)라고 말한다는 발췌. [검색 발췌. 해당 Substack 글 "Atmospheric Value and Distance"를 열었으나 유료 구간이라 본문 확인 불가, 발췌가 어느 글에서 왔는지도 미확인] — [Gurney Substack, Atmospheric Value and Distance](https://jamesgurney.substack.com/p/atmospheric-value-and-distance)

**애니메이션 배경 화가(지브리)의 작업 방식**
- 오가 가즈오(男鹿和雄): 포스터컬러 약 21색을 섞어 쓰고 "If the color gradations are combined well, you can get colors that look like transparent watercolor." 종이를 적시고 마르기 전 30분~1시간 안에 바탕칠(地塗り)을 끝냄. 바탕칠이 나쁘면 그림이 나쁨. [열람] — [Animation Obsessive, "What Kazuo Oga Thinks About When He Thinks About Backgrounds"](https://animationobsessive.substack.com/p/what-kazuo-oga-thinks-about-when)
- 같은 글: "The goal is to get the essential point across effectively"(『トトロの森を描いた人』), 다나카 나오야는 오가가 "extracts the essence of important elements of the scene"한 뒤 덧붙인다고 설명. 오가: "Backgrounds don't express the artist's inner world.", 자기 일은 콘티·레이아웃이 정한 것의 "shape… in concrete terms"를 정하는 것, "Photographs alone can't convey the atmosphere or the scale." 이 글은 빛·그림자 처리 규칙은 다루지 않음. [열람] — [Animation Obsessive](https://animationobsessive.substack.com/p/what-kazuo-oga-thinks-about-when)
- 마스야마 오사무(센과 치히로·포뇨·하울 배경): 하늘을 칠하기 전에 밝은 파랑·어두운 파랑·흰색·회색 4색을 미리 섞어 두고, 두 파랑으로 그라데이션, 구름은 빛 쪽 흰색·그늘 쪽 회색. 하늘은 종이를 미리 적셔 구름 가장자리를 부드럽게. 그림은 평평하게 눕혀 작업. [열람] — [Gurney Journey, "Painting in Ghibli Style" (2018-05)](https://gurneyjourney.blogspot.com/2018/05/painting-in-ghibli-style.html)

**배경과 캐릭터의 관계 (일본 배경 강좌)**
- 배경과 캐릭터가 섞이지 않도록 색상·명도에 차이를 둠. 명도차·색상차가 작으면 캐릭터가 눈에 띄지 않고 시선이 정해지지 않음. 흐림·색수차 같은 효과로 배경 존재감을 낮추는 방법. 간판 글자는 시선을 뺏으므로 약하게. [검색 발췌, CLIP STUDIO 공식 강좌] — [CLIP STUDIO, キャラクターを引き立てる背景の描き方](https://www.clipstudio.net/oekaki/archives/151470), [CLIP STUDIO TIPS, How to Finish Manga Backgrounds to Highlight Characters](https://tips.clip-studio.com/en-us/articles/7164)
- 배경과 캐릭터가 같은 화면에 놓이는 게임 쪽 사례: LoL은 배경을 "canvas"로 보고 배경 < 캐릭터 < VFX < UI 계층을 둠, Dead Cells는 위험 요소에 채도·대비를 집중. [이전 보고서] — [Riot archive](https://archive.runeterra.net/na/riot-official/5E5saupc), [Dead Cells art deep dive](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-)

**색 덩어리는 하늘이 정한다 (야외 장면)**
- Firewatch GDC 2015(Jane Ng): 야외 게임에서 "the biggest chunk of colour is actually determined by the sky", 이야기상 중요한 요소일수록 텍스처 디테일을 더 줌. [검색 발췌. Thumbsticks 기사는 봇 검증 페이지만 열림] — [Thumbsticks, GDC 2015: The Art of Firewatch](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch)

### Inferences
- 모든 자료가 수치 대신 **"덩어리 수를 줄여라 + 대비를 초점에 몰아라 + 덜 중요한 곳은 light-on-light / dark-on-dark로 묻어라"**라는 같은 구조를 말함. 따라서 BGMaster 판정 기준도 "명암 몇 단계"보다 "흑백·posterize로 줄였을 때 큰 덩어리 2~4개로 읽히는가, 가장 강한 대비가 전투영역(또는 주인공 오브젝트) 근처 한 곳에 있는가"로 세우는 편이 출처와 맞음.
- Gurney의 두 규칙을 3D로 옮기면: (1) **한 물체 안에서는** 셀 셰이더의 빛/그늘 단계가 이미 분리를 보장함(밝은 쪽 최저값 > 그늘 쪽 최고값이 되도록 램프·그림자 색을 잡으면 됨). (2) **화면 전체에서는** 재질마다 알베도 명도가 크게 다르면 빛·그늘 덩어리가 깨짐. 즉 "그림 같지 않음"의 원인 상당수는 셰이더보다 **알베도 명도 분산**과 **그림자 덩어리의 모양**일 가능성이 큼(추론).
- 황혼 뉴욕 거리라면 Firewatch 발췌대로 하늘이 화면 색을 지배하는 장면이므로, 그림자·앰비언트 색을 하늘색(황혼의 보라·청색)에서, 빛 웅덩이 색을 창문·가로등(주황)에서 가져와 두 색 계열로 화면을 나누는 것이 화가식 색 설계에 해당함(추론. 이전 보고서의 TF2 따뜻함→차가움 이동과 같은 방향).
- 고정 하이앵글(피치 45°) 카메라는 지평선이 거의 안 보이고 깊이 범위가 짧아서, 거리 기반 공기 원근이 화면에서 거의 작동하지 않음. 화가가 그린 컨셉에서는 대개 **화면 위쪽(먼 쪽)으로 갈수록 밝고 탁하고 차갑게** 처리하는데, 3D에서는 이것이 저절로 생기지 않음(추론. Gurney의 "overshoot" 발췌와 같은 방향: 실제보다 과장해야 보임).

### Gaps
- **명암 덩어리 개수(3~4개), 빛:그늘 면적 비율(예: 2:1 지배), 채도 정점 위치, 그림자 색상 이동 각도** 같은 수치 규칙은 열어 본 1차 자료에서 찾지 못함. Gurney의 『Color and Light』와 Substack 글("Grouping Values", "Chromatic Shadows", "Two Values", "Value Before Color")은 유료이거나 본문이 막혀 있었음([Grouping Values](https://jamesgurney.substack.com/p/grouping-values), [Chromatic Shadows](https://jamesgurney.substack.com/p/chromatic-shadows)). 책 사본(fliphtml5)은 무단 사본으로 보여 쓰지 않음.
- Nathan Fowkes, Edgar Payne(『Composition of Outdoor Painting』의 명암 패턴), Marcos Mateu-Mestre(『Framed Ink』)의 규칙은 이번에 열어 보지 못함.
- 오가 가즈오의 빛·그림자 처리 원칙을 담은 1차 인터뷰(일본어)는 열 수 없었음. Animation Obsessive 글도 빛·그림자는 다루지 않음.
- 일본 미술감독(東地和生 등)의 "배경은 채도·디테일을 낮춘다" 같은 명시적 발언은 찾지 못함(KAI-YOU 인터뷰는 유료).

## 2. 일러스트풍 아이소메트릭·2.5D 게임 배경은 어떻게 만드는가 (쿠키런: 킹덤 포함)

### Takeaway
문서로 확인된 방식은 세 갈래임. **(a) 3D로 렌더한 뒤 그 위에 손으로 덧칠한 정지 배경**(Disco Elysium, Pillars/Tyranny류 프리렌더), **(b) 카메라에 맞춘 단순 3D 형태에 손그림을 투사하고 조명도 2D식으로 칠하듯 다루는 혼합 방식**(Lunarium), **(c) 실시간 3D + 조명·후처리·카메라로 그림 느낌을 내는 방식**(HD-2D, Tunic, Monument Valley, Firewatch). 쿠키런: 킹덤의 전투 배경 제작 방식은 **1차 자료를 찾지 못했음**. 팬 위키에 전투 스테이지 배경이 한 장짜리 PNG(`…_bg.png`)와 "Simple" 변형으로 올라와 있는 정도만 확인됨.

### Cited Findings

**(a) 3D 렌더 → 덧칠**
- Disco Elysium(ZA/UM): "All of our backgrounds are modelled and textured in 3d, then rendered, then painted over." 반면 게임 안의 실시간 에셋은 처음부터 그림처럼 보여야 하므로 UV 위에 직접 칠함("trying to be as artsy as possible about it"). 아이소메트릭은 렌즈 깊이감이 없어 화면이 쉽게 어수선해지므로 모든 모델·실루엣·텍스처가 한눈에 알아보여야 하고, 멀리서 반복되는 잔 디테일은 노이즈 패턴이 된다(Nyquist 주파수 언급). 리볼버 예시: 일부 디테일은 과장, 일부는 제거, 붓 자국 방향으로 시선을 유도. [열람] — [Disco Elysium devblog, Texturing game assets (2016-07-18)](https://discoelysium.com/devblog/2016/07/18/texturing-game-assets)
- Pillars of Eternity / Tyranny / Torment(프리렌더 아이소메트릭, Paul Fish): 장면을 albedo·specular·normal·AO 등 여러 패스로 렌더해 합치고 "along with some final tweaks and additions in Photoshop" 마무리. Tyranny는 "our textures were simplified and hand-painted". 실내·던전은 자연광이 없어 아티스트가 조명을 전부 정하므로 작은 이야기 디테일로 시선을 끌기 쉬움. 블록아웃·컨셉만 보면 필요한 디테일을 과소평가하고, 실제 게임 카메라 거리에서 보고 나서야 "how much detail will be needed"를 깨닫는다. [열람] — [80.lv, How Isometric Environments Are Made](https://80.lv/articles/how-isometric-environments-are-made/)
- Tidal Affair: 아이소메트릭 카메라에 보이는 3면만 가진 큐브로 환경을 짓고 컨셉과 에셋을 나란히 비교. [검색 발췌] — [Game Developer, Tidal Affair visual blog 001](https://gamedeveloper.com/design/tidal-affair-before-the-storm-visual-blog-001-)

**(b) 카메라 정렬 3D + 손그림 투사 + 칠하듯 조명**
- Lunarium(감독 Jixiang): "Some environmental assets are fully modeled in 3D, while others are hand-painted 2D artwork." Unity 안에서 카메라 각도에 맞춘 단순 3D 형태를 손그림 위에 놓고 카메라 투사 UV를 자동 생성. 일반 3D 조명이 맞지 않아 자체 2D 조명 시스템을 만들었고, 이것으로 아티스트가 "each scene as if they were painting a single illustration"처럼 다룸. 실시간 3D 그림자는 플레이어 캐릭터 등 소수만 써서 칠한 배경과 구분되게 함. 페인터리 스타일을 고른 이유는 아이소메트릭 액션 게임에 흔한 "low-poly stylized 3D or pixel art"와 구분하기 위해서. [열람] — [80.lv, How Lunarium Blends Hand-Painted 2D Art with 3D Environments](https://80.lv/articles/how-lunarium-blends-hand-painted-2d-art-with-3d-environments)

**(c) 실시간 3D로 그림 느낌 내기**
- Octopath Traveler(HD-2D, Nintendo Dream 인터뷰 번역): 모리모토 시즈카 "At first, I started using some techniques to add dramatic lighting to the 2D art, but Asano told me that wasn't enough." → "Once I started incorporating some 3D elements, it really gave the visuals a sense of depth." 아사노 도모야 "I wanted to make use of lighting mixed with pixels in a way that emphasized how light shines on objects and how shadows fall." 다카하시 마사시 "if you go too far down the rabbit hole, then it just turns into a pretty picture." [열람] — [Nintendo Everything, Octopath Traveler devs on… visual style (2018-11-03)](https://nintendoeverything.com/octopath-traveler-devs-on-character-origins-visual-style-initial-hd-rumble-plans-much-more/)
- Octopath Traveler II(Famitsu 인터뷰 보도): 초기에는 깊이감이 부족해 밋밋했고, 다른 시점에는 해상도·채도를 너무 올려 도트의 매력을 잃었음. 언제 스크린샷을 찍어도 그림 같은("picture-perfect") 화면을 목표. HD-2D는 동적 조명, 피사계심도, 틸트시프트 같은 후처리를 많이 씀. [검색 발췌. Nintendo Life·Unreal 인터뷰는 403으로 본문 열람 실패] — [Nintendo Life](https://www.nintendolife.com/news/2022/10/octopath-traveler-ii-devs-aimed-to-make-its-hd-2d-visuals-picture-perfect), [Unreal Engine 인터뷰](https://www.unrealengine.com/en-us/developer-interviews/octopath-traveler-ii-builds-a-bigger-bolder-world-in-its-stunning-hd-2d-style), [Wikipedia, HD-2D](https://en.wikipedia.org/wiki/HD-2D)
- Tunic(Andrew Shouldice, Unity/GDC 세션 보도): 고정 카메라 룩은 직교 카메라(가까운 장면) 끝에 원근 카메라(먼 물체)를 붙인 스택 카메라. 직교 카메라에서 디퍼드가 안 돼 라이트 수를 관리해야 했고 "I used precomputed GI to do a lot of the lighting rather than Point lights". 최초의 실험 자체가 조명이었다는 인터뷰. [검색 발췌. Unity 블로그 본문은 404로 열람 실패] — [Unity Blog, Smoke, mirrors and scrolling textures: behind the scenes of Tunic](https://unity.com/blog/games/smoke-mirrors-and-scrolling-textures-behind-the-scenes-of-tunic), [Game Developer, How TUNIC weaves wondrous worlds](https://www.gamedeveloper.com/business/how-tunic-weaves-wondrous-unknowable-worlds-inspired-by-inscrutable-nes-manuals)
- Monument Valley(Ken Wong): 셰이더 시스템으로 "apply colour directly instead of creating a true lighting system"(진짜 조명 대신 색을 직접 지정). [검색 발췌. 인용이 실린 페이지 본문은 열지 못함] — [GDC Vault, The Art of Monument Valley](https://gdcvault.com/play/1022299/The-Art-of-Monument), [Creative Bloq, The making of Monument Valley](https://creativebloq.com/computer-arts/making-monument-valley-71412213)
- Firewatch의 "stylistic fog": 후처리로 안개를 넣고 각 샘플의 안개 색을 **그라데이션 텍스처에서 가져옴**(거리→색 매핑). 재현한 개발자의 메모: 깊이 버퍼가 필요해 MSAA 대신 화면 공간 AA 권장, 투명 물체는 깊이를 쓰지 않아 안개가 안 걸림, Unity 기본 안개와 동시에 쓰지 않음. [열람, 2차 재현 글] — [grrava, Stylistic fog from Firewatch with Unity's PostFX v2 (2018-08)](https://grrava.blogspot.com/2018/08/stylistic-fog-from-firewatch-with.html)
- 이전 보고서에 이미 있는 실시간 사례(재조사 안 함): BLUE PROTOCOL 거리별 그림자 색·원경 SNN 필터, Genshin 구역별 안개·정적 배경 AO 볼륨, Sable 플랫 셰이딩→조명→안개→선 순 쌓기와 거리별 선 불투명도. [이전 보고서] — [CGWORLD BLUE PROTOCOL](https://cgworld.jp/feature/202011-cedec2020-bluep.html), [Genshin slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi), [Sable GDC 2022](https://gamedeveloper.com/gdc2022/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability)

**AFK Arena**
- 리드 환경 아티스트 Chenrui Zeng: 스테인드글라스 미학과 아르누보(무하)의 결합, 작업은 컨셉 스케치 단계에서 시작, AI·3D 도구를 시험했지만 "in the end, I still think hand-drawing is the most important." 2D/3D 파이프라인의 구체 단계는 확인 못함. [검색 발췌. 기사 본문은 잘려서 열람 실패] — [Creative Bloq, "AI can't replicate the soul of a scene"](https://www.creativebloq.com/art/digital-art/ai-cant-replicate-the-soul-of-a-scene-says-afk-arenas-lead-environment-artist), [Creative Bloq, Tim Burton influence](https://www.creativebloq.com/art/digital-art/i-went-wild-with-warped-houses-gnarled-trees-and-jagged-shapes-how-tim-burton-influenced-the-creator-behind-afk-arenas-scene-art)

**쿠키런: 킹덤 / 데브시스터즈**
- 팬 위키의 "Shattered Kingdom" 갤러리에 전투 스테이지 배경이 `Land0007_tm001_bg.png` 같은 단일 이미지와 `Land0007_tm001_bg_simple.png` "(Simple)" 변형으로 올라와 있음. 레이어 분리·패럴랙스 여부, Simple 변형의 용도는 페이지에 설명 없음(작업 중 페이지). [열람] — [Cookie Run Wiki, Shattered Kingdom/Gallery](https://cookierun.wiki/w/Shattered_Kingdom/Gallery)
- 아트 총괄: 이은지 공동 디렉터가 2016년 말 킹덤 프로젝트에 리드 아티스트로 합류해 개발 중후반부터 공동 디렉터를 맡았고 아트 전반을 이끌었다는 인터뷰 보도. 배경 제작 방식은 언급 없음. [검색 발췌] — [아이뉴스24](https://www.inews24.com/view/1351416), [게임메카](https://www.gamemeca.com/view.php?gid=1656759)
- NDC의 쿠키런: 킹덤 관련 기사는 캐릭터 연출(설정·목소리·동작) 중심이고 배경 아트 강연은 찾지 못함. [검색 발췌] — [루리웹, [NDC] 쿠키런 킹덤, 사랑의 '인간 찬가'로 감정을 움직이다](https://m.ruliweb.com/news/read/151741)
- 쿠키런: 모험의 탑(데브시스터즈 첫 3D 액션)의 배경·카툰 렌더링 제작 자료도 찾지 못함. [검색 결과 없음]

### Inferences
- 쿠키런: 킹덤 전투 배경이 단일 PNG로 존재한다는 점은 **2D로 칠한(또는 렌더 후 덧칠한) 한 장 그림**일 가능성을 시사하지만, 위키만으로는 3D 렌더 기반인지, 레이어로 나뉘는지 알 수 없음(추론, 확인 필요). "Simple" 변형은 저사양용 또는 정보량을 줄인 판일 수 있으나 근거 없음.
- 정지 배경을 "덧칠"할 수 있는 게임(Disco, 프리렌더 RPG, 아마 CRK)은 화가가 마지막에 명암 덩어리·초점·가장자리를 손으로 정리함. BGMaster는 실시간 3D이고 카운트다운 연출로 움직이는 오브젝트가 있으므로 이 마지막 "덧칠 단계"가 없음. **그림 같은 느낌의 차이는 이 빠진 덧칠 단계가 하던 일을 무엇이 대신하느냐의 문제**로 볼 수 있음(추론).
- Lunarium·Monument Valley·Tunic의 공통점은 **실시간 조명을 "물리적으로 맞게"가 아니라 "칠하듯" 다룬다**는 것(2D 조명 시스템, 색 직접 지정, 구운 GI). 카메라가 고정된 BGMaster도 같은 이점을 가짐: 빛·그늘 모양을 텍스처·버텍스 컬러·구운 라이트맵에 칠해 넣어도 시점이 바뀌어 깨질 일이 없음(추론. 이전 보고서 결론과 일치).
- HD-2D 사례는 "조명만으로는 부족, 3D 깊이를 더해야 했다"와 "너무 해상도·채도를 올리면 오히려 매력을 잃었다"를 둘 다 보여 줌. 그림 느낌은 정보량을 늘려서가 아니라 **깊이감(공기 원근·피사계심도)과 정보량 절제**의 균형에서 나온다는 근거로 쓸 수 있음.

### Gaps
- 쿠키런: 킹덤 전투 배경의 제작 파이프라인(2D 원화인지, 3D 렌더 후 덧칠인지, 레이어 구성), 데브시스터즈 기술 블로그·NDC·Unite 발표는 찾지 못함. 한국어 검색("쿠키런 킹덤 배경 아트 제작 NDC", "아트 디렉터 인터뷰 배경 원화", "NDC 배경 원화 명암 구도")에서 관련 강연 기사가 나오지 않았음.
- AFK Arena(및 3D인 AFK Journey)의 배경이 2D 원화인지 3D 렌더 덧칠인지 1차 자료 미확인.
- Ni no Kuni(Level-5 × 지브리)의 3D 배경 제작 방식은 이번에 조사하지 못함.
- Firewatch GDC 원 강연(슬라이드·영상)과 Monument Valley GDC 강연 본문은 열지 못함. 둘 다 2차 발췌에 기댐.
- Octopath II의 피사계심도·틸트시프트·블룸 수치나 설정은 1차 자료에서 확인 못함.

## 3. 셀 셰이딩 3D에서 저절로 안 생기는 화가 원리와, 스튜디오가 되살리는 방법

### Takeaway
화가는 화면 전체를 한 번에 설계(큰 명암 덩어리, 하나의 초점, 가장자리 강약, 디테일 기울기, 공기 원근, 모서리 어둡힘)하지만, 3D 렌더러는 물체마다 같은 규칙을 균일하게 적용함. 문서화된 대응은 **텍스처(칠한 디테일·명도 절제), 조명(구운 GI·칠하듯 지정하는 조명·국소광), 후처리(그라데이션 안개·DoF·거리별 선 불투명도), 레이아웃(초점에 대비 몰기·실루엣 합치기)**에 나뉘어 있음. 원리별로 어디서 되살리는지에 대한 표는 아래 Inferences에 정리(대부분 출처 기반 추론).

### Cited Findings
- 디테일 균일성 문제: 블록아웃·컨셉으로는 필요한 디테일을 과소평가하고 실제 게임 카메라 거리에서 봐야 안다 [열람] — [80.lv, Paul Fish](https://80.lv/articles/how-isometric-environments-are-made/); 아이소메트릭은 렌즈 깊이가 없어 쉽게 어수선해지고, 멀리 반복되는 잔 디테일은 노이즈 패턴이 됨 [열람] — [Disco Elysium devblog](https://discoelysium.com/devblog/2016/07/18/texturing-game-assets)
- 디테일 기울기: Firewatch는 이야기상 중요한 요소에 텍스처 디테일을 더 줌 [검색 발췌] — [Thumbsticks](https://www.thumbsticks.com/gdc-2015-the-art-of-firewatch); Puss in Boots는 거리별 디테일 조절, The Mitchells는 "detailed in order to simplify" [이전 보고서] — [befores & afters, Puss in Boots](https://beforesandafters.com/2023/01/11/heres-how-dreamworks-lent-a-whole-new-brand-of-stylized-look-and-feel-to-puss-in-boots-the-last-wish), [befores & afters, The Mitchells](https://beforesandafters.com/2021/04/29/turning-a-painting-into-moving-images-reveals-a-lot-of-things/)
- 명암 덩어리·초점: 덜 중요한 곳은 비슷한 명암을 섞고 초점의 대비를 올림 [열람] — [Sessions College](https://sessions.edu/notes-on-design/looking-at-light-value-structures); light-on-light / dark-on-dark로 묻기 [열람] — [Gurney 2019](https://gurneyjourney.blogspot.com/2019/12/why-should-i-mass-values.html?m=0)
- 조명을 칠하듯: Lunarium 2D 조명 시스템("painting a single illustration"), 실시간 그림자는 소수에게만 [열람] — [80.lv Lunarium](https://80.lv/articles/how-lunarium-blends-hand-painted-2d-art-with-3d-environments); Monument Valley 색 직접 지정 [검색 발췌] — [GDC Vault](https://gdcvault.com/play/1022299/The-Art-of-Monument); Tunic 구운 GI 중심 [검색 발췌] — [Unity Blog](https://unity.com/blog/games/smoke-mirrors-and-scrolling-textures-behind-the-scenes-of-tunic)
- 프리렌더 쪽에서 AO를 별도 패스로 렌더해 합치고 Photoshop으로 마무리 [열람] — [80.lv, Paul Fish](https://80.lv/articles/how-isometric-environments-are-made/); Genshin은 정적 배경에 AO 볼륨 [이전 보고서] — [Genshin slides](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- 공기 원근을 후처리로: Firewatch 그라데이션 텍스처 안개 [열람, 2차] — [grrava](https://grrava.blogspot.com/2018/08/stylistic-fog-from-firewatch-with.html); Genshin 구역별 안개, BLUE PROTOCOL 거리별 그림자 색·원경 필터, Sable 거리별 선 불투명도 [이전 보고서]
- 깊이감을 조명만으로 못 냄: HD-2D 초기 조명 실험은 "wasn't enough", 3D 요소를 넣고서야 깊이감 [열람] — [Nintendo Everything](https://nintendoeverything.com/octopath-traveler-devs-on-character-origins-visual-style-initial-hd-rumble-plans-much-more/)
- 정보량 과잉의 역효과: "if you go too far down the rabbit hole, then it just turns into a pretty picture" [열람] — [Nintendo Everything](https://nintendoeverything.com/octopath-traveler-devs-on-character-origins-visual-style-initial-hd-rumble-plans-much-more/); Octopath II 초기 해상도·채도 과잉 [검색 발췌] — [Nintendo Life](https://www.nintendolife.com/news/2022/10/octopath-traveler-ii-devs-aimed-to-make-its-hd-2d-visuals-picture-perfect)
- 붓 자국 방향으로 시선 유도, 디테일 일부 과장·일부 제거 [열람] — [Disco Elysium devblog](https://discoelysium.com/devblog/2016/07/18/texturing-game-assets)

### Inferences
아래 표는 출처의 사례를 BGMaster 조건(Unity 6 URP 모바일, 피치 45°·요 30° 고정 카메라, 황혼 뉴욕 거리, 셀 셰이딩 + 외곽선)에 맞춰 정리한 **추론·권고**임. "저절로 안 생기는 이유"도 추론.

| 화가 원리 | 3D 셀 셰이딩에서 저절로 안 생기는 이유(추론) | 되살리는 자리 | 근거가 된 사례 |
|---|---|---|---|
| 큰 명암 덩어리 2~4개 | 빛/그늘이 물체·면마다 노멀로 따로 정해져 작은 조각으로 흩어짐. 재질마다 알베도 명도가 달라 같은 그늘 안에서도 명도가 튐 | **텍스처**: 알베도 명도 폭 압축(같은 덩어리 안 재질끼리 명도 근접). **레이아웃/조명**: 큰 그림자를 드리우는 형태(건물·차양)를 의도적으로 배치해 그늘 덩어리를 잇기. 노멀 평탄화로 잔 단계 제거 | Gurney 2019, GVSU, Sessions; 셀 그림자 단계는 이전 보고서 |
| 하나의 초점과 대비 예산 | 조명이 화면 전체에 균일. 외곽선도 어디서나 같은 굵기·농도라 대비가 고르게 퍼짐 | **조명**: 전투영역·주인공 오브젝트에 빛 웅덩이(국소광·발광·구운 라이트맵). **후처리**: 비네트, 가장자리 대비·채도 감소. **레이아웃**: 가장 강한 명도차는 한 곳에만 | Sessions, Gurney 2019, Paul Fish(실내 조명으로 시선 유도), LoL 계층(이전 보고서) |
| 디테일 기울기 | 텍스처·지오메트리 밀도가 전 화면 균일. Tripo·2k 텍스처는 가장자리 소품까지 같은 정보량 | **텍스처**: 화면 가장자리·위쪽 에셋은 디테일·명도 대비를 줄인 판. **선**: 가장자리·그늘 속 외곽선 농도 낮추기. **레이아웃**: 가장자리 실루엣 병합 | Disco, Firewatch(중요 요소에 디테일), Puss/Mitchells(이전 보고서), CLAUDE.md §2의 "샷 밖은 실루엣과 색 덩어리" 방침과도 일치 |
| 공기 원근 | 45° 하이앵글은 카메라→지면 거리 차가 작아 거리 안개가 거의 안 걸림 | **후처리**: 깊이 대신 화면 높이·월드 Z(먼 쪽) 기반 그라데이션 안개, Firewatch식 그라데이션 텍스처. 먼 쪽은 밝고 탁하고 차갑게, Gurney 발췌대로 과장 | Firewatch(grrava), 교육 자료, Genshin·BLUE PROTOCOL(이전 보고서) |
| 색 온도 설계(따뜻한 빛·차가운 그늘) | 디렉셔널 하나 + 앰비언트 하나면 그늘 색이 한 가지. 황혼은 직사광이 약해 빛·그늘 구분 자체가 약해짐 | **조명**: 하늘(황혼 보라·청)에서 그늘·앰비언트 색, 창문·가로등(주황)에서 빛 웅덩이 색. 그늘 색을 구역별로 다르게. **텍스처**: 칠한 반사광(따뜻한 바닥 근처 벽 아래) | Firewatch(하늘이 색 덩어리 결정), TF2·BLUE PROTOCOL(이전 보고서) |
| 가장자리 강약(잃은 가장자리) | 셀 단계는 경계가 전부 단단하고, 외곽선은 모든 경계를 같은 강도로 강조 | **셰이더/후처리**: 그늘 덩어리 안, 비슷한 명도끼리 맞닿은 경계에서 외곽선 생략·약화. 먼 쪽 선 불투명도 감소 | Gurney(대비는 보여 줄 곳에만), GVSU(인접 명암 대비로 가장자리 강조), Sable 거리별 선(이전 보고서), 마스야마 하늘 젖은 종이로 부드러운 가장자리 |
| 모서리·접촉 어둡힘(칠한 AO) | 모바일에서 SSAO는 비싸거나 꺼져 있음. 셀 셰이더는 AO를 단계 밖에서 무시하기 쉬움 | **텍스처/버텍스 컬러**: 벽 밑·처마 밑·물체 접지부에 칠한 어둡힘, 구운 AO. **조명**: 구운 GI | Paul Fish(AO 패스 합성), Genshin AO 볼륨(이전 보고서), Tunic 구운 GI(검색 발췌) |
| 마지막 손질(덧칠) | 실시간이라 화가가 마지막에 화면을 정리하는 단계가 없음 | **화면 단위 조절**: 고정 카메라이므로 화면 공간 마스크(구역별 밝기·채도·안개)로 "덧칠"을 흉내. 컨셉과 같은 자리를 잘라 나란히 비교 | Disco(렌더 후 덧칠), Lunarium(장면을 한 장 그림처럼 조명) |

- 셀 셰이딩 자체(단계·그림자 색·외곽선)는 이전 보고서가 다룬 "물체 단위" 규칙이고, 이번 조사가 가리키는 차이는 대부분 **화면 단위** 규칙(덩어리·초점·기울기·공기)임. 사용자가 의심하는 "조명/그림자/셰이더" 중 셰이더는 물체 단위라 효과가 제한적이고, **조명 배치(빛 웅덩이, 큰 그늘 덩어리)와 화면 단위 후처리, 알베도 명도 절제**가 더 큰 지렛대일 가능성이 높음(추론).

### Gaps
- 셀 셰이딩 게임이 "화면 단위 명암 덩어리"를 어떻게 관리하는지(예: 그림자 투사용 보이지 않는 차폐물, 구역별 그늘 색 볼륨)를 직접 설명한 1차 자료는 이번에 찾지 못함. 위 표의 해당 칸은 추론.
- 고정 하이앵글 카메라용 높이·화면 기반 안개를 쓴 출시 게임의 문서는 찾지 못함(Firewatch는 1인칭, 거리 기반).
- 모바일 URP에서 각 방법의 비용 수치는 이번 범위 밖.

## 4. 3D 장면이 "그림처럼 읽히는지" 판정하는 체크리스트

### Takeaway
출처가 직접 주는 점검법은 **흑백 변환·posterize·눈 가늘게 뜨기·작게 줄여 보기**와 **덩어리 수·대비 위치 확인**임. 3D 게임 쪽에서는 "언제 찍어도 그림 같은 스크린샷"(Octopath II), "게임 카메라 거리에서 보기"(Paul Fish), "장면을 한 장 그림처럼 조명"(Lunarium)이 판정 기준으로 쓰였음. 나머지 항목은 이 출처들에서 끌어낸 권고.

### Cited Findings
- 흑백 변환, Photoshop posterize로 명암 그룹 수 줄이기, squint로 큰 명암 형태만 남기기 [열람] — [Sessions College](https://sessions.edu/notes-on-design/looking-at-light-value-structures)
- 작게 줄였을 때·멀리서 봤을 때 읽혀야 함("reads from across the room or when reduced to a tiny size") [열람] — [Gurney 2019](https://gurneyjourney.blogspot.com/2019/12/why-should-i-mass-values.html?m=0)
- 3값 연습: 눈을 가늘게 떠 큰 빛·그늘 형태만 남긴 뒤 세 명암으로만 칠해 보기 [검색 발췌] — [The Atelier Newsletter, The 3-Value Practice](https://the-atelier-of-figurative-arts.kit.com/posts/the-3-value-practice-a-game-changing-exercise-to-master-light-and-shadow-the-atelier-newsletter)
- 실제 게임 카메라 거리에서 확인해야 필요한 디테일이 보임 [열람] — [80.lv, Paul Fish](https://80.lv/articles/how-isometric-environments-are-made/)
- 아이소메트릭에서는 모든 모델·실루엣·텍스처가 한눈에 알아보여야 하고, 같은 물건이 가까이서나 멀리서나 같은 인상이어야 함 [열람] — [Disco Elysium devblog](https://discoelysium.com/devblog/2016/07/18/texturing-game-assets)
- 언제 스크린샷을 찍어도 그림 같은 화면 [검색 발췌] — [Nintendo Life](https://www.nintendolife.com/news/2022/10/octopath-traveler-ii-devs-aimed-to-make-its-hd-2d-visuals-picture-perfect)
- 배경과 캐릭터의 색상·명도 차이가 작으면 캐릭터가 묻히고 시선이 안 정해짐 [검색 발췌] — [CLIP STUDIO 강좌](https://www.clipstudio.net/oekaki/archives/151470)

### Inferences
BGMaster 전투 배경용 점검표(권고. 모두 고정 전투 카메라 캡처 한 장과 컨셉 같은 자리 크롭으로 확인):
1. **흑백 + posterize 3~4단계**로 바꿨을 때 큰 덩어리 2~4개로 읽히는가. 잘게 쪼개진 명암 조각(창문·간판·소품 하나하나가 따로 튀는 것)이 보이면 알베도 명도 또는 그늘 모양 문제.
2. **가장 강한 명도 대비가 어디에 있는가.** 전투영역 또는 주인공 오브젝트 근처 한 곳이어야 함. 화면 가장자리에 더 센 대비가 있으면 시선을 뺏음.
3. **채도 정점이 어디에 있는가.** 빛 웅덩이 중심(황혼이면 창문·가로등 빛이 바닥에 떨어진 곳)에 있고, 그늘·먼 쪽은 탁한가.
4. **빛 계열과 그늘 계열이 분리되는가.** 한 물체 안에서 빛 쪽 최저값 > 그늘 쪽 최고값(Gurney 규칙 1). 화면 전체에서 그늘 덩어리가 서로 이어지는가.
5. **화면 위쪽(먼 쪽)이 더 밝고 탁하고 차가운가**(공기 원근). 컨셉보다 약하면 과장.
6. **가장자리 강약**: 그늘 속·비슷한 명도끼리 맞닿은 곳의 외곽선이 줄었는가. 모든 선이 같은 농도면 판화처럼 보임.
7. **디테일 기울기**: 화면 가장자리·위쪽의 정보량(텍스처 대비, 소품 수)이 중심보다 낮은가.
8. **접지·모서리 어둡힘**: 벽 밑, 처마 밑, 물체 접지부에 칠한(또는 구운) 어둡힘이 있는가.
9. **캐릭터가 올라갈 바닥**: 전투영역 바닥이 캐릭터와 명도·색상 차이를 충분히 두고, 그 위 잔무늬·글자가 약한가.
10. **썸네일 테스트**: 화면을 아주 작게(예: 폭 200px) 줄여 컨셉 썸네일과 나란히 놓았을 때 같은 그림으로 읽히는가.

### Gaps
- 게임 스튜디오가 "그림처럼 읽히는가"를 판정하는 공식 체크리스트를 공개한 1차 자료는 찾지 못함. 위 목록은 화가 교육 자료와 사례에서 끌어낸 권고.
- 명암 덩어리 수, 대비·채도 예산을 수치로 판정하는 도구(히스토그램 기준 등)를 쓴 사례 자료는 찾지 못함.
