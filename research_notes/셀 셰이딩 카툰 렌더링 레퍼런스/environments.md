# 셀 셰이딩 카툰 환경 아트 디렉션과 제작 방법 (고정 하이앵글 카메라, 여러 분위기)

조사일: 2026-11-26. 아래 "Cited Findings"의 모든 항목은 실제로 열어서 내용을 확인한 URL입니다. 검색 결과 요약으로만 보았거나 열리지 않은 URL(403/404/연결 실패)의 내용은 모두 각 절의 "Gaps"에 UNVERIFIED로 옮겼습니다.
출처 표기: [1차] = 개발자/아티스트 본인 글이나 발표 자료, [1차-보관본] = 1차 글의 보관 사본, [2차] = 기자나 제3자의 요약.

## 1. 스타일 게임은 바이옴, 시간대, 분위기가 크게 달라도 하나의 비주얼 정체성을 어떻게 유지하는가 (불변 규칙과 구역별 조절값)

### Takeaway
확인된 1차 자료가 말하는 방식은 같습니다. 불변 규칙 몇 개(형태와 명도 단순화, 렌더링을 바꾸는 일관된 "시스템", 모든 물체에 같은 외곽선·그림자 규칙, 게임플레이 계층)를 먼저 고정합니다. 그 다음 구역마다 팔레트나 그라디언트 맵, 안개 값, 분위기를 상징하는 한두 가지 요소("이 원소에서 덤불 속 꽃은 무엇인가")만 바꿉니다. 바꿔도 되는 값으로 정체성을 표현하지 못하면 그 변형은 하나로 묶여 보이지 않습니다(Riot의 Cloud 원소 사례).

### Cited Findings
- Riot은 Summoner's Rift 시각 스타일 목표를 이렇게 적었습니다. 명료함은 "minimizes visual clutter"하는 아트를 뜻하고, 목표는 "simplifying shapes and values to make for easy visual reads"입니다. 이렇게 해서 지도 전체에 하나로 묶인 painted 스타일을 만든다고 합니다. [1차-보관본, Riot Dev Blog "Defining the Rift's Visual Style", 2014-11-08, 작성자 이름 없음] — [Riot Dev Blog (archive)](https://archive.runeterra.net/na/riot-official/5E5saupc)
- 같은 글은 환경과 몬스터를 painterly 기준선 위에 두고 "more graphic elements"를 섞어 화풍이 제각각인 챔피언이 모두 어울리게 했다고 씁니다. 또 "hard polygon edges or crunchy, overly realistic textures" 같은 기술 흔적을 피하고, 칠한 요소로 "define edges and hide the tech"한다고 합니다. — [Riot Dev Blog (archive)](https://archive.runeterra.net/na/riot-official/5E5saupc)
- Riot의 원소 협곡(Elemental Rift) 변형: 기본 구조("three lanes, a jungle, Baron pit, dragon pit, and two bases")는 그대로 두었고 "The game wouldn't be reinvented"라고 했습니다. 원소마다 바뀐 것은 지형과 대표 소품입니다. Infernal은 무너진 벽, 그을린 덤불, 지배적인 빨강이고, Ocean은 물에 잠긴 정글과 덤불 속 꽃입니다. 리드 게임 디자이너 Mark "Riot Scruffy" Yetter는 팀이 계속 "What's our flower in the brush for this element?"라고 물었다고 말합니다. [1차] — [Riot "Unleashing the Elements"](https://www.leagueoflegends.com/en-us/news/dev/unleashing-the-elements/)
- 실패 사례: Cloud 원소는 하나로 묶이는 처리를 끝내 찾지 못했습니다. Daniel "Riot Rovient" Leaver는 "I just wish we'd been able to find the thing to make the map feel cohesive."라고 말했습니다. [1차] — [Riot "Unleashing the Elements"](https://www.leagueoflegends.com/en-us/news/dev/unleashing-the-elements/)
- miHoYo(원신) 발표 자료: 렌더링은 "PBR based stylized rendering"이고, PBR이 "keeps the light and shadow effects of the entire environment uniform"하게 해 준다고 합니다. 다만 "Not completely energy conservative"이며 "The lighting models of different materials are altered based on art requirements"라고 씁니다. 실시간 조명이 "Time of day"와 "Dynamic weather"를 처리합니다. [1차, Zhenzhong Yi, miHoYo, Unite Seoul 2020 발표를 Unity Japan이 다시 올린 자료] — [miHoYo deck (Docswell)](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- 같은 자료의 일관성 원칙은 "Systematic transformation allows the resulting picture to appear more unified"이고, 경고는 "Cool-looking technologies do not necessarily match the style of our game"입니다(p14). 아트 목표는 "Fresh, bright, clean, anime-like"이고 "Dirty, noisy, dark"는 피합니다(p12). "A clearer image is more conducive to our game's art style"(p11)라고도 씁니다. — [miHoYo deck](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- 원신의 구역별 조절값: "The volumetric fog can be controlled with different parameters in different areas"(p47). 아트 팀에는 god ray용 "adjustable parameters"가 주어집니다(p50). ACES 파이프라인은 "does not fit our game's style"하다고 보고 쓰지 않았고, 셰이더 안에서 hue shift를 흉내 내며 최종 컬러 그레이딩에 톤매핑 곡선을 포함했습니다(p77–80). — [miHoYo deck](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Dead Cells(Motion Twin): 실내 레벨은 보색 팔레트로 갇힌 느낌을 내고, 실외 레벨은 유사색 팔레트로 깊이를 내며 보색 포인트로 실내와 구분합니다. 반복되는 게임플레이 오브젝트는 하나의 시각 언어(세로 깃발, 원형 돌 구조물)를 공유합니다. 패럴랙스 텍스처는 그레이스케일로 그리고 그라디언트 맵으로 팔레트를 입히므로 그라디언트 맵만 바꿔도 바이옴 전체의 인상이 바뀝니다. [1차, Gwenaël Massé] — [Game Developer: Dead Cells art deep dive](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-)
- 젤다 야숨(BotW) GDC 2017에서 Satoru Takizawa는 Wind Waker의 에셋이 "stayed original and fresh, even after ten years"했던 점을 기반으로 삼았다고 말합니다. 슬로건은 "Refreshing and full-flavoured"였고, 목표는 "makes it easy to lie"하면서도 "a feeling of reality"를 주는 스타일, 즉 "A reality players can sink in to"였습니다. Wind Waker HD 스타일은 물리·화학 게임플레이에 비해 너무 과장되어 그대로 쓰지 않았습니다. [2차, Thumbsticks의 발표 보도] — [Thumbsticks GDC17 report](https://www.thumbsticks.com/gdc17-designing-zelda-breath-of-the-wild/)
- Hi-Fi Rush(Tango Gameworks, GDC 2024): 캐릭터와 환경을 포함한 게임 전체에 "a deferred toon renderer created for toon shading a 3D world in a 2D way"를 썼고, UE4에서 네이티브 해상도 60 FPS로 돌렸습니다. 다룬 주제는 comic shader, toon light, shadows, static shadow maps, GI, toon face shadow입니다. 이 요약에는 구체적인 규칙이 없습니다. [2차, 80.lv의 Kosuke Tanaka·Takashi Komada 발표 요약] — [80.lv Hi-Fi Rush](https://80.lv/articles/the-making-of-hi-fi-rush-s-3d-toon-rendering-style)
- Sea of Thieves(Rare, GDC 2018 Ryan Stevenson): 발표 요지는 "how a few simple rules can permeate through all aspects of a game's visuals to create a unique stylized look"입니다. 규칙 자체는 이 요약에 나오지 않습니다. [2차] — [80.lv GDC18 Sea of Thieves](https://80.lv/articles/gdc18-visual-adventures-on-sea-of-thieves)
- Unity 스타일 가이드는 셀 셰이딩이라면 모든 물체의 외곽선·그림자 규칙이 같아야 하고, 로우폴리라면 세계 전체에서 단순화 수준이 같아야 한다고 씁니다. 고정 팔레트를 쓰면 "every new piece of art automatically fits"하고, 흔한 실수는 다른 에셋이 함께 쓰는 색을 건너뛴 에셋이라고 합니다. [엔진 회사 글, 게임 개발사 1차 자료 아님] — [Unity: game art styles guide](https://unity.com/blog/game-art-styles-guide)

### Inferences
- BGMaster의 불변 규칙 후보: (a) 외곽선 두께·색 규칙, (b) 셀 밴드 수와 그림자 경계 규칙, (c) 형태·명도 단순화 수준(로우폴리 단순화 정도), (d) 게임플레이 시각 계층(아래 3절), (e) 텍스처 기술 흔적 금지(사실적 노이즈, 딱딱한 폴리곤 모서리 노출). 테마별 조절값 후보: 팔레트·그라디언트 맵, 키라이트 색과 그림자 색, 안개 값(색, 시작 거리, 밀도), god ray와 발광 강도, 테마를 상징하는 "덤불 속 꽃" 한두 개.
- Riot Cloud 원소의 교훈: 분위기(구름, 바람)가 형태나 색으로 번역되지 않으면 정체성이 생기지 않습니다. 테마 브리프에는 "이 테마의 꽃"(바로 읽히는 대표 형태와 색)을 반드시 한 줄로 적게 하는 것이 좋습니다. 이것은 추론입니다.
- 원신의 "systematic transformation" 원칙과 Dead Cells의 그라디언트 맵 방식을 합치면, 같은 지오메트리·셰이더 위에서 팔레트 데이터만 바꿔 테마를 바꾸는 구조(우버 셰이더 + 테마별 팔레트)가 정체성 유지에 가장 유리합니다. 이것은 추론이며, 셰이더를 바꾸는 일은 사용자 결정 사항입니다.

### Gaps
- UNVERIFIED: Takizawa가 "각 젤다마다 화풍이 다른 이유"를 설명한 Zelda Dungeon 기사(https://www.zeldadungeon.net/?p=127438)는 403으로 열리지 않았습니다.
- UNVERIFIED: Sea of Thieves를 "carved out of wood" 같은 painterly 스타일로 본 평가(PCGamesN)와 "사실적 물 시뮬레이션 위에 스타일을 얹는다"는 접근(MCV, PC Gamer)은 검색 요약으로만 보았습니다.
- 실제 규칙은 GDC Vault 영상에만 있어 확인하지 못했습니다: Sea of Thieves "Visual Adventures"의 규칙 목록, Hi-Fi Rush의 밴드·외곽선·하프톤 규칙, BotW 발표의 시간대·날씨 처리.
- 확인할 자료를 찾지 못한 게임: Genshin 지역별 팔레트, Fortnite, Ni no Kuni, Okami, Cult of the Lamb, Dragon Quest, Animal Crossing, Splatoon, Supercell. 이 게임들에 대한 일반적 서술은 출처가 없어 넣지 않았습니다.
- UNVERIFIED: 원신 램프 텍스처가 낮/밤 틴트로 바뀐다는 설명은 팬이 만든 셰이더 위키(HoyoToon)와 커뮤니티 분석에만 있고 공식 자료가 아닙니다. 열어 보지도 않았습니다.

## 2. 색과 명도 설계 (명도 그룹, 컬러 스크립트와 무드보드, 팔레트, 색상 이동 그림자, 어두운 장면의 가독성, 발광, 안개 띠)

### Takeaway
확인된 자료가 말하는 핵심은 세 가지입니다. 명도를 먼저 잡고 색은 나중에 맞춥니다. 대비는 예산처럼 아껴 써서 게임플레이 요소에만 줍니다. 어둡거나 그늘진 곳에서는 AO나 접지 처리가 없으면 물체가 떠 보입니다. 컬러 스크립트는 게임 단위에서도 약점을 찾는 도구로 쓰였습니다(Hades). 픽사 컬러 스크립트 원문은 열지 못했습니다.

### Cited Findings
- Hades에서 Supergiant는 "visualize the color script of the game" 연습으로 경험의 "oddities or weakness"를 찾았고, 그 과정에서 일부 바이옴 아이디어가 빠졌습니다(MCV 기사 캡션). 초기 Tartarus 컨셉은 "darker and more muted than what we shipped"였습니다(캡션이며 Jen Zee의 인용은 아님). [1차 인터뷰와 기사 캡션 혼재] — [MCV: Behind the art of Hades](https://mcvuk.com/business-news/behind-the-art-of-hades-we-value-artistic-integrity-and-excellence-in-artistic-craft-at-supergiant-however-were-first-and-foremost-a-game-design-lead-team/)
- Jen Zee: "I generally consider art ideas disposable until the gameplay and narrative harden up enough to serve as a solid foundation." 서사와 톤이 바뀌면서 프리프로덕션 중에 "pivoting to pen and ink"했습니다. — [MCV: Behind the art of Hades](https://mcvuk.com/business-news/behind-the-art-of-hades-we-value-artistic-integrity-and-excellence-in-artistic-craft-at-supergiant-however-were-first-and-foremost-a-game-design-lead-team/)
- Dead Cells: 배경은 색끼리 부드럽게 섞이게 하되 배경과 충돌 지형은 "have to contrast as much as possible"하게 합니다. 사다리나 발판 같은 상호작용 요소의 대비는 배경과 장애물 사이에 둡니다. 적, 투사체, 주문에는 "high levels of saturation, contrast and brightness so the immediate danger is quickly identifiable"를 줍니다. [1차, Gwenaël Massé] — [Game Developer: Dead Cells](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-)
- 대비 예산: "Contrast draws attention, and if everything is drawing attention, nothing will." "Too much contrast in too many places is equally confusing." 바닥 디테일은 "its difference between it's light and dark values is small so as not to draw attention"하게 합니다. 저자의 DIGHARD 수정 사례는 배경을 어둡게, 걸을 수 있는 면을 밝게, 캐릭터를 더 밝게 바꾼 것입니다. Limbo는 반대로 배경이 밝고 게임플레이 요소가 매우 어둡습니다. [블로그, Peter Angstadt] — [Game Developer: reduce visual confusion](https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game)
- 명도 먼저: Leo Brynielsson은 장면 전체의 값과 대비를 맞추는 일이 가장 어려웠고 여러 번 반복했다고 말합니다. 따뜻한 스포트라이트로 큰 나무를 초점으로 잡고, 그늘에는 보라색 조명을 넣어 따뜻한 톤과 대비시켰습니다. 그림자에 색상 이동을 준 예입니다. 방향광 하나와 강한 앰비언트로 차분한 기본을 만들었습니다. [1차, 개인 작업 인터뷰] — [80.lv: Stylized look in environment design](https://80.lv/articles/stylized-look-in-environment-design)
- 원신: AO가 없으면 "Characters and scenery that are already in shadow appear to be floating"(p26). "To match the art style, shadows needed to provide enough details up close"(p17). 안개는 "Camera view based"(p48)이고 구역마다 따로 조절합니다(p47). — [miHoYo deck](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- 흑백(명도) 게임은 대비에 기대고, 플레이어·적·수집품이 배경과 구분되어야 합니다. 컬러 게임에서는 가장 많이 쓰는 색을 다시 씁니다. [엔진 회사 글] — [Unity: game art styles guide](https://unity.com/blog/game-art-styles-guide)

### Inferences
- 어두운 테마(던전, 밤 축제, 수중): Dead Cells와 Angstadt의 규칙을 하이앵글 전투에 옮기면 이렇게 됩니다. 주변부는 어둡고 좁은 명도 범위에, 전투 바닥은 주변보다 한 단계 밝게, 캐릭터는 그보다 밝거나 채도가 높게 둡니다. 발광(등불, 네온)은 주변부의 초점으로 쓰되, 캐릭터보다 밝은 발광이 전투 바닥 가까이에 오지 않게 합니다. 이것은 추론입니다.
- 셀 셰이딩에서 그림자 쪽 물체가 떠 보이는 문제(원신 p26)는 그림자 밴드에 접지 처리(AO, 접촉 그림자 띠)를 따로 넣어야 한다는 뜻으로 읽힙니다. 이것은 추론입니다.
- 테마마다 "그레이스케일 캡처"를 증거 이미지 하나로 남기면 명도 그룹을 검수할 수 있습니다(4절 참고).

### Gaps
- UNVERIFIED: 픽사 컬러 스크립트. Ralph Eggleston이 "map of the color"라고 정의했고 조명팀이 장면별 팔레트를 참고한다는 MoMA 인터뷰 전사본(https://www.moma.org/interactives/redstudio/interviews/behind/content/eggleston/assets/transcripts.php)은 403으로 열리지 않았습니다. Toy Story의 파스텔 컬러 스크립트와 FernGully 이야기는 검색 요약(Cartoon Brew, Hyperallergic)으로만 보았습니다.
- UNVERIFIED: "어두운 배경을 정돈해 두면 밝은 곳이 자연스럽게 초점이 된다"와 "지수 안개로 적과 배경을 분리한다"는 Valve 관련 설계 블로그(Patreon) 내용은 검색 요약뿐입니다.
- UNVERIFIED: Xbox 접근성 가이드라인의 고대비 모드에서 UI와 배경 대비 7:1 이상 기준(devdocs.xbox.com 102)은 열어 보지 않았습니다.
- UNVERIFIED: 탑다운 던전 조명 규칙 기사(gamineai.com, 2026)는 열지 않았고 신뢰도도 낮습니다.
- 셀 셰이딩 전용 야간 가독성 자료(예: 밤 장면 그림자 색을 순흑으로 둘지 색상 이동으로 둘지)는 1차 자료를 찾지 못했습니다.

## 3. 탑다운·하이앵글 게임의 가독성 (차분한 플레이 바닥, 실루엣·대비 계층, 디테일 밀도, 손그림 텍스처)

### Takeaway
가장 명시적인 1차 자료는 Riot입니다. 환경은 맨 아래 "canvas"이고 캐릭터, VFX, UI가 차례로 그 위에 올라갑니다. 지도는 챔피언을 "sit behind and frame them clearly"해야 합니다. 원소 협곡에서는 장식 아트가 게임플레이 정보를 가린 사례가 실제로 나왔습니다. 디테일은 지오메트리보다 텍스처에 두고, 노이즈 대신 넓은 색면과 선택 영역 안의 붓질을 쓰는 것이 확인된 손그림 관행입니다.

### Cited Findings
- Riot 시각 계층: 배경은 "sits behind everything else and serves as a canvas for other elements"입니다. 캐릭터는 두 번째로 잘 보여야 해서 늘 챔피언 위치를 찾을 수 있어야 하고, VFX는 세 번째라 한타에서도 위협이 읽혀야 하며, UI는 맨 위지만 "slim and small as possible to avoid obscuring gameplay"합니다. 아트는 "a soft visual indicator that subtlety suggests the path"이어야 합니다. — [Riot Dev Blog (archive)](https://archive.runeterra.net/na/riot-official/5E5saupc)
- Riot 리드 아티스트 Oliver Chipping: "The map should always relate to the champions, but it also needs to sit behind and frame them clearly." [2차 기사가 Riot 개발 블로그를 인용] — [PCGamesN](https://www.pcgamesn.com/how-riots-summoners-rift-update-is-improving-clarity-in-league-of-legends)
- Riot 원소 협곡: 부 아트 디렉터 Danny "Riot Danky" Kim은 "Clear gameplay communication was our top priority"라며 "if you add too much art it can cover up what the gameplay experience is supposed to convey"라고 말했습니다. 실제 문제도 있었습니다. 안개 오버레이가 전장의 안개와 속도 구역을 보기 어렵게 했고, 초기 Alcove는 입구를 덤불이 가려 "clearer brush openings"로 고쳤습니다. Cloud의 속도 구역은 크기 때문에 스킬샷을 맞기 쉬워져 플레이어가 피했습니다. 구조물이 무너지면 기지를 덤불이 덮는 아이디어는 "took control away from players"해서 뺐습니다. [1차] — [Riot "Unleashing the Elements"](https://www.leagueoflegends.com/en-us/news/dev/unleashing-the-elements/)
- 디테일은 텍스처에: Stéphane Charré는 메시를 단순하게 두고 디테일을 텍스처에 넣었습니다. 장면 전체가 약 13k 삼각형이고, 기본 형태에서 시작해 실루엣이 읽힐 때까지만 지오메트리를 더했습니다. 대부분의 재질은 albedo 하나에 투명·광택용 맵 몇 개만 썼고, 형태를 과장하려고 물체를 휘거나 늘렸습니다. [1차, 아티스트 본인] — [80.lv: Charré hand-painted environment](https://80.lv/articles/004adk-studying-a-hand-painted-stylized-environment)
- 손그림 텍스처 관행(Charré): 빛이 오는 방향을 정하고 그에 맞춰 칠합니다(바위 틈 안쪽은 어둡게, 빛을 받는 모서리는 밝게). 선택 영역 안에서 칠해 결과물이 "less dirty"하게 합니다. 색을 선택 영역으로 분리하면 읽기 쉬워집니다. 순서는 빠른 블록 → 큰 디테일(바위 형태, 나무 결) → 색 변화와 명암 → 2~3단계 반복입니다. 브러시는 Soft Round, Hard Round, Hard Lines, 텍스처 브러시 하나로 제한했습니다. — [80.lv: Charré](https://80.lv/articles/004adk-studying-a-hand-painted-stylized-environment)
- Brynielsson: 몇 개의 재사용 줄기·뿌리·가지 덩어리로 나무를 조립해 에셋 수를 줄였습니다. 타일 텍스처는 최소로 하고 버텍스 컬러로 섞었습니다(나무껍질 2종, 이끼 1종). 붓 느낌을 남기려 높이 맵을 Photoshop으로 칠한 뒤 노멀로 바꿨고, 돌의 노멀 디테일은 약하게 두었습니다. — [80.lv: Brynielsson](https://80.lv/articles/stylized-look-in-environment-design)
- 실루엣 테스트: 주인공을 검은 덩어리로 그려 보고 누군지 알아볼 수 있는지 봅니다. [엔진 회사 글] — [Unity: game art styles guide](https://unity.com/blog/game-art-styles-guide)
- 그레이스케일 테스트: "Take a screenshot, desaturate it, and see if you can immediately and easily understand the image." — [Game Developer: reduce visual confusion](https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game)
- 원신: "A clearer image is more conducive to our game's art style"이고, 피할 것은 "Dirty, noisy, dark"입니다. — [miHoYo deck](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)

### Inferences
- BGMaster 전투 배경에 맞춘 계층(Riot 계층을 옮긴 추론): 전투 바닥(가장 차분함, 좁은 명도 범위, 의미 없는 문양 없음) < 주변 테마 프랍과 건물(형태와 색으로 테마를 보여 줌) < 캐릭터(가장 높은 명도·채도 대비) < VFX < UI. 이것은 프로젝트 CLAUDE.md의 "전투영역 도로 위의 문양이나 의미 없는 횡단보도" 금지와도 맞습니다.
- 원소 협곡의 안개와 덤불 사례는 테마 분위기용 오버레이(안개, 수중 코스틱, 눈 입자)가 전투 바닥 위에 깔리면 가독성 문제가 생길 수 있다는 실제 근거입니다. 분위기 효과는 주변부와 화면 위쪽에 두고 바닥 위에서는 약하게 하는 규칙을 둘 만합니다. 이것은 추론입니다.
- 하이앵글 고정 카메라에서 "최소 디테일 크기"를 픽셀이나 m 단위로 적은 1차 자료는 찾지 못했습니다(Gaps). Charré의 "실루엣이 읽힐 때까지만 지오메트리"와 Angstadt의 "바닥 디테일은 명도 차를 작게"가 지금 확인된 기준의 전부입니다.

### Gaps
- UNVERIFIED: Polycount 위키 손그림 텍스처 문서(http://wiki.polycount.com/wiki/HandPaintedTextures)는 연결이 거부되어 열지 못했습니다. 포럼 요약에 나온 "hand-painted는 보통 diffuse only"라는 말은 검색 요약뿐입니다.
- 고정 하이앵글 카메라에서 화면상 최소 특징 크기(예: N px 미만의 디테일 금지)를 수치로 적은 1차 자료는 찾지 못했습니다.
- UNVERIFIED: Tunic(고정 하이앵글 카메라)의 조명·가독성 기법을 다룬 Unity 블로그(smoke-mirrors-and-scrolling-textures)는 404였습니다. 검색 요약에 나온 "precomputed GI를 많이 썼다", "가벼운 손길로 플레이어를 안내한다"는 내용은 확인하지 못했습니다.
- Supercell, Riot TFT/와일드 리프트, Hades의 캐릭터 대 배경 대비 규칙을 적은 1차 자료는 찾지 못했습니다. MCV의 Hades 기사에는 가독성 이야기가 없습니다.

## 4. 제작 파이프라인 관행 (스타일 가이드·아트 바이블, 레퍼런스 시트, 모듈 킷, 스타일 테스트와 버티컬 슬라이스, 여러 아티스트(그리고 AI 에이전트)에게 스타일을 전달하는 법)

### Takeaway
확인된 자료에서 반복되는 관행은 이렇습니다. 짧은 아트 바이블(스타일, 팔레트, 형태 규칙, 레퍼런스 이미지)을 두고 새 아트를 그 기준에 대어 봅니다. 게임플레이가 굳기 전의 아트 아이디어는 버릴 수 있는 것으로 봅니다. 불변 규칙은 데이터와 시스템으로 고정하고, 재사용 조각과 타일 텍스처로 에셋 수를 줄입니다. 버티컬 슬라이스나 스타일 테스트 절차를 적은 1차 자료는 찾지 못했습니다.

### Cited Findings
- 아트 바이블은 한 쪽이어도 됩니다. 스타일, 색 팔레트, 형태 규칙, 원하는 느낌을 담은 레퍼런스 이미지를 적고, 새 아트를 이 기준에 대어 보며, 스타일을 매번 같은 말로 설명하는 데 씁니다. 시작 전에 제약(해상도, 고정 팔레트, 형태 언어)을 정하라고 합니다. [엔진 회사 글] — [Unity: game art styles guide](https://unity.com/blog/game-art-styles-guide)
- Supergiant의 순서: 게임플레이와 서사가 먼저 굳고 아트는 그때까지 "disposable"입니다. 회사는 "first and foremost a game design-led team"입니다. 2D 에셋은 "We relied completely on Photoshop"으로 만들었고, 환경 텍스처는 약 1,400장이 출시되었습니다(환경 담당 Joanne Tran). — [MCV: Behind the art of Hades](https://mcvuk.com/business-news/behind-the-art-of-hades-we-value-artistic-integrity-and-excellence-in-artistic-craft-at-supergiant-however-were-first-and-foremost-a-game-design-lead-team/)
- 레퍼런스부터: Charré는 주 레퍼런스(Friedemann Allmenroeder 작품) 하나와 보조 레퍼런스(Sketchfab 작가 여럿)를 모으고, 시작 전에 범위가 분명한 컨셉을 머릿속에 두었습니다. — [80.lv: Charré](https://80.lv/articles/004adk-studying-a-hand-painted-stylized-environment)
- 모듈과 재사용: 재사용 덩어리 몇 개로 나무를 조립하고, 모듈 이음매는 데칼과 버텍스 페인트로 숨겼습니다. 조명 테스트는 블록아웃 단계에서 했고, 베이크 조명이 그림자 품질에서 더 나았습니다. — [80.lv: Brynielsson](https://80.lv/articles/stylized-look-in-environment-design)
- 데이터로 바이옴 바꾸기: 그레이스케일로 그린 텍스처에 그라디언트 맵을 바꿔 바이옴 전체의 인상을 바꿉니다. 바이옴 순서는 손으로 설계하고, 엘리베이터나 터널 같은 전환을 넣어 세계가 논리적으로 느껴지게 합니다. — [Game Developer: Dead Cells](https://gamedeveloper.com/production/art-design-deep-dive-giving-back-colors-to-cryptic-worlds-in-i-dead-cells-i-)
- 기능을 더하는 일에 대한 경계: "Cool-looking technologies do not necessarily match the style of our game"(miHoYo p14). 셰이더 안에서 hue shift를 흉내 내 "assets need no changes"이게 하는 등, 에셋을 건드리지 않고 시스템에서 바꾸는 방식을 택했습니다(p80). — [miHoYo deck](https://www.docswell.com/s/UnityJapan/KWRPQ5-210617-unity-dojo20211mihoyozhenzhongyi)
- Riot은 처음부터 목표를 다섯 개로 나누고 우선순위를 매겼습니다(Clarity and Readability, Visual Fidelity, Gameplay, Thematic Cohesion, Performance). 원소 협곡에서는 각 원소에 "덤불 속 꽃"을 무엇으로 할지를 팀의 반복 질문으로 썼습니다. — [Riot Dev Blog (archive)](https://archive.runeterra.net/na/riot-official/5E5saupc); [Riot "Unleashing the Elements"](https://www.leagueoflegends.com/en-us/news/dev/unleashing-the-elements/)

### Inferences
- AI 에이전트에게 스타일을 전달할 때 옮겨 쓸 만한 것(추론): (1) 한 쪽짜리 불변 규칙 목록. 외곽선, 밴드, 그림자 색 규칙, 바닥 명도 범위, 금지 항목을 적고 모든 테마 브리프에 그대로 붙입니다. (2) 테마별 조절값 표. 팔레트, 키라이트, 안개, 발광, "이 테마의 꽃"을 적습니다. (3) 주 레퍼런스 하나와 보조 레퍼런스 몇 개만 둡니다(Charré). (4) 검수용 테스트 이미지 묶음. 그레이스케일 캡처(Angstadt), 캐릭터 실루엣 검은 덩어리 캡처(Unity), 전투 바닥 위 캐릭터 대비 캡처를 넣습니다. 이 구성은 BGMaster의 G0~G7 관문과 독립 검수 구조에 맞습니다.
- "게임플레이가 굳기 전 아트는 버릴 수 있다"(Zee)와 "기능 추가 경계"(miHoYo)는 G0 컨셉 승인 전에 모델링하지 않고 공유 셰이더 변경을 사용자 결정으로 두는 프로젝트 규칙과 같은 방향입니다.

### Gaps
- 버티컬 슬라이스나 스타일 테스트를 먼저 만들고 대량 생산에 들어가는 절차를 적은 1차 스튜디오 자료(GDC 등)는 열어서 확인한 것이 없습니다. Sea of Thieves GDC 2018은 요약에 "a few simple rules"라는 말만 있습니다.
- UNVERIFIED: 아트 바이블 구성 템플릿(비주얼 정체성, 팔레트, 조명과 분위기, 환경 등)과 "Art Bible은 톤과 룩, Style Guide는 기술 구현"이라는 구분은 학생 프로젝트와 템플릿 사이트의 검색 요약으로만 보았고 1차 스튜디오 자료가 아닙니다.
- UNVERIFIED: Eggleston이 기본 컨셉 → 컨셉 스케치 → 컬러 팔레트 → 컬러 스크립트 순으로 일했다는 WALL-E 인터뷰(2009, AWN/Animation Mentor)는 검색 요약뿐입니다.
- Riot, Supercell 등 여러 아티스트에게 스타일을 전달하는 내부 절차(리뷰 주기, 승인 단계)를 적은 1차 자료는 찾지 못했습니다. Riot VFX 스타일 가이드 글(nexus.leagueoflegends.com/en-us/2017/10/dev-leagues-vfx-style-guide/)은 홈페이지로 리다이렉트되어 열지 못했습니다.
