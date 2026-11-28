"""World layout of ModernCity (Blender metres; origin = battle-area centre, +Y = screen top / north).

The single source of truth for where things stand: mc_build places instances from it, mc_guides draws the ground
guide from it, mc_export writes the Unity layout JSON from the placed instances.

Bands (north to south): shop row front y 16.8 | far sidewalk 14.8-16.8 | road 8.8-14.8 (two 3 m lanes) |
plaza 8.8 .. -9.2 (battle area x +-10, y +-7.5) | canal edge y -9.2, water z -1.35 | canal to y -27 | far bank.
"""

PLAZA_N, ROAD_S, ROAD_N, WALK_N, SHOP_Y = 8.8, 8.8, 14.8, 16.8, 16.8
CANAL_N, CANAL_S, WATER_Z, ROAD_Z = -9.2, -27.0, -1.35, -0.15
LANE_EAST, LANE_WEST = 10.3, 13.3          # eastbound near lane (bus stop side), westbound far lane
CROSSWALKS = (-15.0, 15.0)                 # crosswalk centre x
CROSSWALK_W = 3.6
SHOP_DEPTH = 10.0
CLOCK_SQUARE = (4.5, 13.5)                 # gap in the shop row (x) where the clocktower stands back
CLOCKTOWER = (9.0, 26.0)
FOOTBRIDGE_X = (16.6, 19.4)
PONTOON_X = 11.0
STEPS_X = (-16.5, -12.5)
GATE_X = (10.2, 11.8)

# (prefab, name, (x, y, z), yaw, zone)
P = []


def put(prefab, name, loc, yaw=0.0, zone="", scale=1.0):
    P.append(dict(prefab=prefab, name=name, loc=tuple(loc), yaw=yaw, zone=zone, scale=scale))


def build_layout():
    P.clear()
    # ground
    put("SM_Ground", "Ground painted", (0, 0, 0), zone="Ground")
    put("SM_GroundOuter", "Ground outer", (0, 0, 0), zone="Ground")
    put("SM_CanalWall", "Canal walls", (0, 0, 0), zone="Screen Bottom")
    put("SM_Water", "Canal water", (0, 0, 0), zone="Screen Bottom")

    # screen top: shop row (front at SHOP_Y), clocktower square in a gap
    designs = ["SM_ShopStore", "SM_ShopCafe", "SM_ShopBakery", "SM_ShopOffice"]
    slots = [x for x in range(-50, 50, 9)]          # left edges every 9 m: -50 .. 49
    k = 0
    for x0 in slots:
        cx = x0 + 4.5
        if CLOCK_SQUARE[0] <= cx <= CLOCK_SQUARE[1]:
            continue
        d = designs[k % 4]
        put(d, f"Shop {k:02d}", (cx, SHOP_Y + SHOP_DEPTH / 2, 0), zone="Backdrop")
        if k % 3 == 0:
            put("SM_RoofAC", f"Roof AC {k:02d}", (cx - 2.0, SHOP_Y + 6.0, 13.36), zone="Backdrop")
        if k % 4 == 1:
            put("SM_WaterTank", f"Water tank {k:02d}", (cx + 1.8, SHOP_Y + 7.0, 13.36), zone="Backdrop")
        k += 1
    put("SM_Clocktower", "Clocktower", (CLOCKTOWER[0], CLOCKTOWER[1], 0), zone="Backdrop")
    put("SM_ClockHandHour", "Clock hand hour", (0, 0, 0), zone="Backdrop")     # placed in mc_build (clock centre)
    put("SM_ClockHandMinute", "Clock hand minute", (0, 0, 0), zone="Backdrop")

    # far sidewalk dressing
    for i, x in enumerate((-20.0, -7.5, 3.0, 21.0)):
        put("SM_Planter", f"Shop planter {i}", (x, 15.9, 0), zone="Screen Top")
    # signals: far side faces the plaza (walk light seen from the battle camera), near side faces the shops
    put("SM_SignalPole", "Signal far left", (CROSSWALKS[0] + 2.2, 15.15, 0), 0, "Screen Top")
    put("SM_SignalPole", "Signal far right", (CROSSWALKS[1] + 2.2, 15.15, 0), 0, "Screen Top")
    # the lit walk figure on the far signals (seen from the battle camera): blinks in a loop
    put("SM_WalkLight", "Walk light left", (CROSSWALKS[0] + 2.2, 15.15, 0), 0, "Loop")
    put("SM_WalkLight", "Walk light right", (CROSSWALKS[1] + 2.2, 15.15, 0), 0, "Loop")
    put("SM_SignalPole", "Signal near left", (CROSSWALKS[0] - 2.2, 8.45, 0), 180, "Screen Top")
    put("SM_SignalPole", "Signal near right", (CROSSWALKS[1] - 2.2, 8.45, 0), 180, "Screen Top")
    # plaza curb: bus stop, lamps, a small tree
    put("SM_BusShelter", "Bus shelter", (-4.2, 8.0, 0), 180, "Screen Top")
    put("SM_BusTotem", "Bus stop totem", (-1.6, 8.2, 0), 0, "Screen Top")
    put("SM_StreetLamp", "Lamp curb 1", (2.5, 8.35, 0), 0, "Screen Top")
    put("SM_StreetLamp", "Lamp curb 2", (11.5, 8.35, 0), 0, "Screen Top")
    put("SM_StreetLamp", "Lamp curb 3", (-22.0, 8.35, 0), 0, "Screen Top")
    put("SM_StreetTree", "Tree curb", (6.8, 8.1, 0), 0, "Screen Top")
    # vehicles on the road
    put("SM_Bus", "Bus", (-7.8, LANE_EAST, ROAD_Z), 0, "Entrance")   # stops clear of the crosswalk
    import mc_regions as R          # bus door leaves at their place on the bus (parented to the bus in Unity)
    for which, name in (("rear", "Bus door rear"), ("mid", "Bus door middle")):
        Lx, W, H = R.VEHICLES["bus"]
        u0, u1 = R.BUS_DOORS[which]
        put("SM_BusDoor" + ("Rear" if which == "rear" else "Mid"), name,
            (-7.8 - Lx / 2 + (u0 + u1) / 2 * Lx, LANE_EAST - W / 2 - 0.027, ROAD_Z), 0, "Entrance")
    put("SM_Taxi", "Taxi", (9.5, LANE_EAST, ROAD_Z), 0, "Screen Top")
    put("SM_Hatch", "Hatchback", (2.0, LANE_WEST, ROAD_Z), 180, "Screen Top")
    put("SM_Van", "Van", (19.5, LANE_WEST, ROAD_Z), 180, "Loop")

    # screen left: corner convenience store facing east, bike dock, two trees with ring benches
    put("SM_CornerStore", "Corner store", (-25.0, 4.0, 0), 90, "Screen Left")
    put("SM_ElecCabinet", "Electric cabinet", (-19.4, -1.8, 0), 90, "Screen Left")
    put("SM_Bin", "Bin left", (-19.3, -0.1, 0), 0, "Screen Left")
    put("SM_StreetTree", "Tree left north", (-16.9, 5.3, 0), 0, "Screen Left")
    put("SM_RingBench", "Ring bench north", (-16.9, 5.3, 0), 0, "Screen Left")
    put("SM_StreetTree", "Tree left south", (-16.6, -5.0, 0), 0, "Screen Left")
    put("SM_RingBench", "Ring bench south", (-16.6, -5.0, 0), 0, "Screen Left")
    put("SM_BikeDock", "Bike dock", (-15.6, -0.6, 0), 90, "Screen Left")
    put("SM_Scooter", "Scooter 1", (-14.0, -3.4, 0), 70, "Screen Left")
    put("SM_Scooter", "Scooter 2", (-13.3, -3.9, 0), 64, "Screen Left")

    # screen right: kiosk with tables, a tree, a bin, the footbridge
    put("SM_Kiosk", "Coffee kiosk", (15.6, 3.6, 0), -90, "Screen Right")
    put("SM_CafeSet", "Cafe table 1", (12.6, 1.0, 0), 8, "Screen Right")
    put("SM_CafeSet", "Cafe table 2", (14.2, -1.6, 0), -12, "Screen Right")
    put("SM_StreetTree", "Tree right", (18.9, 5.6, 0), 0, "Screen Right")
    put("SM_Bin", "Bin right", (17.6, 1.4, 0), 0, "Screen Right")
    put("SM_Footbridge", "Footbridge", ((FOOTBRIDGE_X[0] + FOOTBRIDGE_X[1]) / 2, 0, 0), 0, "Screen Right")
    put("SM_Planter", "Planter right", (21.5, 1.5, 0), 90, "Screen Right")

    # screen bottom: railing along the canal (gaps for the steps and the gate), steps, water-taxi landing
    x = -48.0
    i = 0
    while x < 48.0:
        x1 = x + 3.0
        clear_steps = x1 <= STEPS_X[0] or x >= STEPS_X[1]
        clear_gate = x1 <= GATE_X[0] or x >= GATE_X[1]
        if clear_steps and clear_gate:
            put("SM_Railing", f"Railing {i:02d}", (x + 1.5, CANAL_N + 0.2, 0), 0, "Screen Bottom")
        i += 1
        x = x1
    put("SM_LandingSteps", "Landing steps", ((STEPS_X[0] + STEPS_X[1]) / 2, CANAL_N, 0), 0, "Screen Bottom")
    put("SM_TaxiLanding", "Water taxi landing", (PONTOON_X, CANAL_N, 0), 0, "Screen Bottom")
    put("SM_WaterTaxi", "Water taxi", (PONTOON_X, CANAL_N - 5.1, WATER_Z), 0, "Screen Bottom")   # moored at the landing

    # far: glass towers behind the shop row, skyline card, far bank shops
    for i, (prefab, x, y) in enumerate((("SM_TowerA", -34, 50), ("SM_TowerB", -12, 58), ("SM_TowerC", 20, 52),
                                        ("SM_TowerD", 40, 46), ("SM_TowerB", -44, 72), ("SM_TowerA", 6, 80),
                                        ("SM_TowerD", 30, 76))):
        put(prefab, f"Tower {i}", (x, y, 0), 0, "Backdrop")
    put("SM_SkylineCard", "Skyline", (0, 0, 0), 0, "Backdrop")
    for i, x in enumerate(range(-45, 50, 9)):
        put(["SM_ShopOffice", "SM_ShopBakery", "SM_ShopCafe"][i % 3], f"Far bank {i:02d}",
            (x, CANAL_S - 1.0 - SHOP_DEPTH / 2 - 4.0, 0), 180, "Backdrop")
    return P
