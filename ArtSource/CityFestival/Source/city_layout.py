"""City Festival layout: battle area in the centre, theme props on all four sides (user's standing rule).

Blender axes: +X right, +Y back of the scene (top of screen), -Y toward the camera. Battle area x -14.5..14.5,
y -6..6. The layout was made for the old ortho camera (half-height 10.6, pitch 43.8 deg, ground x -17.8..17.8); since
2026-11-25 the battle camera is perspective (BattleCameraDefaults: FOV 27, 48 deg down), which sees ground only
to about x +-15 at the arena's middle, so the West and East strips are mostly off screen. Props there turn 45-70 deg toward the arena: at +-90 their
front would be edge-on to the camera (only the side shows), diagonally it faces both the arena and the camera.
South is the camera side: nothing there may rise above 1.1 m except the two corner lamps that carry the
side bulb strings. Nothing overhead may cross the arena on screen: a point at height h shows ~0.9*h m further
north at screen centre, up to ~1.45*h at the top edge, so the front bulb string (revision 2) moved to the West / East edges. Each entry: put(prop, x, y, yaw_deg, z, zone). FOOTPRINT is the blockout box (w, d, h) of a prop
before rotation, used until the real prop exists.
"""
FOOTPRINT = {
    "SM_Facade_A": (6.4, 4.0, 9.0), "SM_Facade_B": (6.4, 4.0, 6.6), "SM_Facade_C": (6.4, 4.0, 9.6),
    "SM_Facade_D": (6.4, 4.0, 7.2),
    "SM_SidewalkBlock": (4.0, 4.0, 0.15),
    "SM_ExitArch": (7.0, 1.2, 5.0), "SM_Stage": (6.0, 3.2, 5.0), "SM_SpeakerStack": (0.9, 0.9, 2.0),
    "SM_FoodTruck_A": (5.6, 2.3, 3.0), "SM_FoodTruck_B": (5.6, 2.3, 3.0),
    "SM_StreetLamp": (0.6, 0.6, 5.5), "SM_TrafficLight": (1.6, 0.6, 5.0), "SM_BalloonCluster": (0.9, 0.9, 2.8),
    "SM_BusShelter": (3.6, 1.6, 2.6), "SM_VendingMachine": (1.0, 0.8, 1.9), "SM_BikeRack": (2.4, 1.8, 1.0),
    "SM_Bins": (1.2, 0.6, 1.1),
    "SM_CanopyTent_A": (3.0, 3.0, 3.0), "SM_CanopyTent_B": (3.0, 3.0, 3.0), "SM_ScooterRow": (2.4, 1.6, 1.1),
    "SM_PicnicSet": (2.0, 1.8, 0.8),
    "SM_WaterBarrier": (2.0, 0.6, 0.8), "SM_TrafficCone": (0.4, 0.4, 0.7), "SM_CrowdBarricade": (2.2, 0.5, 1.1),
    "SM_Planter": (1.6, 0.8, 1.0), "SM_Bench": (1.8, 0.6, 0.8), "SM_AFrameSign": (0.6, 0.6, 1.0),
    "SM_LitterPatch": (2.2, 2.2, 0.1),
    "SM_BulbString_A": (13.0, 0.2, 0.8), "SM_BulbString_B": (28.0, 0.2, 0.8), "SM_Bunting": (30.0, 0.2, 0.6),
    "SM_ArenaFloor": (29.8, 12.8, 0.25), "SM_StreetGround": (60.0, 40.0, 0.01),
}

L = []


def put(prop, x, y, yaw=0.0, z=0.0, zone="", name=None):
    L.append(dict(prop=prop, x=x, y=y, yaw=yaw, z=z, zone=zone, name=name))


# ground
put("SM_StreetGround", 0, 0, zone="Ground")
put("SM_ArenaFloor", 0, 0, zone="Ground")
for x in range(-18, 19, 4):                                   # north sidewalk, 4 m modules
    put("SM_SidewalkBlock", x, 8.5, zone="North")
for y in (-4, 0, 4):                                          # west / east sidewalk strips
    put("SM_SidewalkBlock", -17.0, y, zone="West")
    put("SM_SidewalkBlock", 17.0, y, zone="East")

# North: storefront block, landmark exit arch, stage, food trucks
for x, v in ((-16.0, "A"), (-9.6, "C"), (-3.2, "B"), (3.2, "D"), (9.6, "A"), (16.0, "C")):
    put(f"SM_Facade_{v}", x, 10.5, zone="North")
put("SM_ExitArch", 0.0, 7.4, zone="North", name="Exit Arch")
put("SM_Stage", -10.0, 8.3, zone="North")
put("SM_SpeakerStack", -13.7, 7.4, zone="North")
put("SM_SpeakerStack", -6.3, 7.4, zone="North")
put("SM_FoodTruck_A", 6.9, 8.1, zone="North")
put("SM_FoodTruck_B", 12.6, 8.2, yaw=-4, zone="North")
put("SM_StreetLamp", -4.4, 7.0, zone="North")
put("SM_StreetLamp", 4.4, 7.0, zone="North")
put("SM_BalloonCluster", -3.3, 7.3, zone="North")
put("SM_BalloonCluster", 3.3, 7.3, zone="North")
put("SM_Bunting", 0.0, 9.9, z=5.6, zone="Overhead")

# West: sidewalk corner (turned toward the arena, +X, and the camera)
put("SM_BusShelter", -16.7, 0.4, yaw=70, zone="West")
put("SM_VendingMachine", -16.1, 3.5, yaw=45, zone="West")
put("SM_VendingMachine", -16.0, 4.8, yaw=45, zone="West")
put("SM_Bins", -15.9, -2.4, yaw=45, zone="West")
put("SM_BikeRack", -16.4, -4.5, yaw=70, zone="West")
put("SM_StreetLamp", -15.4, -6.4, zone="West")
put("SM_StreetLamp", -15.4, 6.6, zone="West")

# East: food court (faces the arena = -X)
put("SM_CanopyTent_A", 16.9, 3.1, yaw=-45, zone="East")
put("SM_CanopyTent_B", 16.9, -0.9, yaw=-45, zone="East")
put("SM_ScooterRow", 16.2, -4.2, yaw=-70, zone="East")
put("SM_TrafficLight", 15.6, 6.6, yaw=-90, zone="East")
put("SM_StreetLamp", 15.4, -6.4, zone="East")
put("SM_PicnicSet", 16.2, -8.7, yaw=-20, zone="East")
put("SM_PicnicSet", 12.9, -9.6, yaw=15, zone="East")

# South: road closure, low only (<= 1.1 m), gap in the middle
# set-dressing: barriers pushed into place by hand, not on a ruler
for x, yaw in ((-12.6, -3), (-10.4, 2), (10.4, -2), (12.6, 4)):
    put("SM_WaterBarrier", x, -7.3, yaw=yaw, zone="South")
for x, yaw in ((-7.4, 5), (7.4, -4)):
    put("SM_CrowdBarricade", x, -7.2, yaw=yaw, zone="South")
for x, y in ((-5.4, -7.0), (-4.8, -7.6), (5.0, -7.1), (5.6, -7.7), (-0.9, -7.4), (0.9, -7.4)):
    put("SM_TrafficCone", x, y, yaw=x * 17 % 60, zone="South")
put("SM_Planter", -2.7, -8.4, zone="South")
put("SM_Planter", 2.7, -8.4, zone="South")
put("SM_Bench", -9.0, -8.8, yaw=180, zone="South")
put("SM_Bench", 9.0, -8.8, yaw=180, zone="South")
put("SM_AFrameSign", -14.2, -7.6, yaw=25, zone="South")
put("SM_AFrameSign", 14.0, -7.5, yaw=-20, zone="South")
put("SM_Planter", -16.4, -8.6, yaw=90, zone="South")

# wear cues (set-dressing): litter where people queued - trucks, stage, food court
put("SM_LitterPatch", 9.6, 6.3, yaw=20, zone="North")
put("SM_LitterPatch", -10.0, 6.3, yaw=-35, zone="North")
put("SM_LitterPatch", 15.6, -6.6, yaw=70, zone="East")

# Overhead: back string over the north lamps; side strings along the West / East lamp pairs (yaw 90: the string
# runs north-south). The old front string at y -6.6 projected across the middle of the arena (QA revision 2).
put("SM_BulbString_A", -15.4, 0.0, yaw=90, zone="Overhead")
put("SM_BulbString_A", 15.5, 0.0, yaw=90, zone="Overhead")
put("SM_BulbString_B", 0.0, 6.4, z=4.6, zone="Overhead")

# Props standing fully on a sidewalk slab sit on its top (0.15 m), not on the road (revision 2: they were sunk
# 15 cm, which buried the scooter and bike wheels). Props that straddle the slab edge (tents, facades) stay on the
# road so no leg floats. Overhead dressing keeps its own heights.
SIDEWALK_TOP = 0.15
SIDEWALKS = [(-20.0, 20.0, 6.5, 10.5), (-19.0, -15.0, -6.0, 6.0), (15.0, 19.0, -6.0, 6.0)]   # x0, x1, y0, y1


def _on_sidewalk(e):
    import math
    w, d, _ = FOOTPRINT[e["prop"]]
    a = math.radians(e["yaw"])
    hx = abs(math.cos(a)) * w / 2 + abs(math.sin(a)) * d / 2
    hy = abs(math.sin(a)) * w / 2 + abs(math.cos(a)) * d / 2
    return any(x0 <= e["x"] - hx and e["x"] + hx <= x1 and y0 <= e["y"] - hy and e["y"] + hy <= y1
               for x0, x1, y0, y1 in SIDEWALKS)


for _e in L:
    if _e["zone"] not in ("Ground", "Overhead") and _e["prop"] != "SM_SidewalkBlock" and _on_sidewalk(_e):
        _e["z"] += SIDEWALK_TOP
