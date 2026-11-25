"""Steampunk airship dock layout (G1 blockout). Source of truth: ArtSource/Steampunk/PRODUCTION.md ## Zone map.

Blender axes: +X right, +Y back of the scene (top of screen), -Y toward the camera. Battle area x -14.5..14.5,
y -6..6, deck top z 0. Battle camera BattleCameraDefaults (perspective, FOV 27, 48 deg down, Blender (0,-23.2,26)).

Zone-map numbers used here (do not change without the user, via theme-revision once G1 passes):
- Arena edge band 0..0.8 m outside the line: flush, nothing standing (nothing at |x| < 15.3 for y in -6.8..6.8).
- North: iron apron y +6.8..+9; gondola y +9.3..+12, stern x ~ -11; envelope belly x -10..+8 over the apron,
  3.5..5 m up; pipe bridge ~2.2 m; caged lamps ~1.2 m; crane jib tip x ~ +12, y ~ +8, ~4.0 m; load 2..3.5 m.
- South: deck y -6.8..-8.0, <= 1.1 m; every north face y <= -6.8; shadow rule from the north face:
  north_face_y + 1.34*h <= -6.05; hose reel 0.9 m at y -7.5; railing y -7.8, posts every 2 m.
- West / East: real objects x 15.3..24+, visible strip x 15.3..~17.4, important things y +4..+9;
  West tall pieces only at y >= +3.5 (sun shadow), y +2..+3.5 low only.
- Overhead: only at y >= +6.8 or |x| >= 15.3; nothing across the sky over the arena.
- Background: everything below deck level (clouds, buoys, distant airship).
- Sun: azimuth ~200 deg (SSW), elevation >= 35 deg.
- Revision 1 (imagination boost, PRODUCTION.md zone map note): gas line glass + governor, bridge dial + flow meter,
  armillary sphere, gondola drive + gears, capstan flywheels, envelope lanterns, signal lamp + semaphore, calliope
  puffs, crane gear, copper airship vane, pneumatic tube receivers + capsules, telegraph. Moving parts sit at their
  pivot (z = pivot) and are animated in Unity by SteampunkMotion (SteampunkBuilder.AttachMotion).

Each entry: put(prop, x, y, yaw_deg, z, zone). FOOTPRINT is the blockout box (w, d, h) before rotation;
for zone "Overhead" z is the box BOTTOM; otherwise boxes stand on z.
"""
FOOTPRINT = {
    # ground pieces (h = slab thickness, top at z)
    "SM_DeckFloor": (48.0, 14.8, 0.4), "SM_ArenaFloor": (29.0, 12.0, 0.02), "SM_Apron": (48.0, 2.2, 0.4),
    "SM_DeckEdgeTruss": (48.0, 0.6, 3.6), "SM_CloudSea": (400.0, 400.0, 0.01),
    # North
    "SM_Gondola": (19.0, 2.8, 2.5), "SM_Propeller": (0.5, 2.2, 2.2), "SM_StemExhaust": (0.5, 0.5, 0.6),
    "SM_Envelope": (18.0, 7.0, 6.0), "SM_Gangway": (1.6, 1.4, 0.3), "SM_PipeBridgeLeg": (0.3, 0.5, 2.5), "SM_PipeBridgeBeam": (3.0, 0.5, 0.4),
    "SM_GasPipe": (11.1, 0.35, 0.4), "SM_FillHose": (0.3, 0.3, 1.1), "SM_GasTankRack": (2.6, 1.2, 2.5),
    "SM_Bollard": (0.5, 0.5, 0.6), "SM_Capstan": (0.9, 0.9, 0.9),
    "SM_NorthRailing": (14.3, 0.12, 1.0), "SM_GasPipeLink": (0.35, 0.55, 0.4), "SM_CagedLampLow": (0.4, 0.4, 1.2),
    "SM_CraneJib": (5.0, 0.6, 0.7), "SM_CraneLoad": (1.3, 1.3, 1.5), "SM_CraneHookLine": (0.06, 0.06, 0.1),
    "SM_CraneWorkLamp": (0.4, 0.4, 0.6),
    "SM_GasBuoy": (1.2, 1.2, 1.6), "SM_DistantAirship": (6.4, 2.3, 2.3),
    # West
    "SM_BoilerHouse": (5.5, 5.0, 4.5), "SM_BoilerFront": (0.9, 1.9, 2.1), "SM_BoilerStack": (1.1, 1.1, 14.0),
    "SM_MooringTower": (3.2, 3.2, 22.0), "SM_TallGasLamp": (0.3, 0.3, 3.4), "SM_MachineBase": (8.7, 15.8, 0.45), "SM_TowerPlinth": (8.7, 3.5, 0.45),
    # East
    "SM_CraneBase": (2.2, 2.2, 3.6), "SM_CrateStack": (1.6, 1.6, 1.8), "SM_Crate": (1.1, 1.1, 1.1),
    "SM_Barrels": (1.3, 0.8, 1.0), "SM_Winch": (1.1, 1.0, 0.9), "SM_HandCart": (1.5, 0.8, 0.9),
    "SM_LiftCage": (2.4, 2.4, 3.2), "SM_WindMast": (0.4, 0.4, 3.75),
    # South
    "SM_SouthRailing": (13.0, 0.12, 0.9), "SM_MooringLines": (0.1, 0.1, 0.1), "SM_SteamExhaust": (1.2, 0.5, 0.45), "SM_SteamStack": (3.0, 2.5, 4.5), "SM_RailLantern": (0.3, 0.3, 1.1), "SM_RailPost": (0.15, 0.15, 0.9),
    "SM_BallastBags": (1.3, 0.6, 0.45), "SM_ToolChest": (1.0, 0.5, 0.57), "SM_HoseReel": (1.0, 0.45, 0.9),
    # Revision 1 (imagination boost); moving parts are boxes around their pivot (z = pivot, see steam_props)
    "SM_PropellerBlades": (0.4, 1.0, 1.0), "SM_Governor": (0.3, 0.3, 0.87), "SM_GovernorSpin": (0.8, 0.25, 0.45),
    "SM_GasGlass": (0.4, 0.4, 0.45), "SM_GasGlassV": (0.4, 0.4, 0.5), "SM_BridgeDial": (1.0, 0.5, 0.9),
    "SM_DialNeedle": (0.1, 0.1, 0.3), "SM_FlowMeter": (0.32, 0.32, 0.35), "SM_FlowPaddle": (0.2, 0.2, 0.24),
    "SM_ArmillaryRod": (0.3, 0.3, 1.0), "SM_ArmillaryRing1": (1.2, 0.1, 1.2), "SM_ArmillaryRing2": (1.0, 1.0, 0.1),
    "SM_ArmillaryRing3": (0.1, 0.9, 0.9), "SM_GondolaDrive": (18.0, 0.5, 1.2), "SM_GondolaGear": (0.75, 0.1, 0.75),
    "SM_GondolaPinion": (0.45, 0.1, 0.45),
    "SM_CapstanFlywheel": (0.95, 0.95, 0.3), "SM_EnvelopeLantern": (0.4, 0.4, 1.6), "SM_SignalLamp": (0.5, 0.5, 0.62),
    "SM_SemaphoreMast": (0.3, 0.3, 3.3), "SM_SemaphoreArm": (0.95, 0.05, 0.16), "SM_CraneBigGear": (1.4, 0.3, 1.4),
    "SM_WindVane": (0.56, 0.2, 0.25), "SM_TubeReceiver": (0.5, 0.45, 0.88), "SM_TubeCapsule": (0.3, 0.2, 0.2),
    "SM_Telegraph": (0.4, 0.28, 0.98), "SM_TelegraphLever": (0.07, 0.07, 0.22), "SM_CalliopePuff": (0.25, 0.2, 0.32),
    "SM_PneumaticTube": (13.0, 0.22, 0.84),
}

L = []


def put(prop, x, y, yaw=0.0, z=0.0, zone="", name=None):
    L.append(dict(prop=prop, x=x, y=y, yaw=yaw, z=z, zone=zone, name=name))


# ---------------------------------------------------------------- ground (deck top is z 0)
put("SM_DeckFloor", 0, -0.6, zone="Ground")          # y -8.0 .. +6.8, planks
put("SM_ArenaFloor", 0, 0, z=0.001, zone="Ground")    # the 29 x 12 battle area (same planks, flat)
put("SM_Apron", 0, 7.9, zone="Ground")                 # iron mooring apron y +6.8 .. +9.0
put("SM_MachineBase", -19.65, 0.5, z=0.0, zone="Ground")   # West iron base x -15.3 .. -24, flush join
put("SM_MachineBase", 19.65, 0.5, z=0.0, zone="Ground")    # East iron base
put("SM_TowerPlinth", -19.65, 10.75, zone="Ground")         # West base juts north under the mooring tower (G1 screen V1)
put("SM_DeckEdgeTruss", 0, -7.7, z=-4.0, zone="Ground")    # open truss under the south deck edge
put("SM_CloudSea", 0, 0, z=-28.0, zone="Ground")

# ---------------------------------------------------------------- North (top of screen)
put("SM_Gondola", -1.5, 10.65, zone="North")                       # x -11 .. +8, moored alongside (G1 screen N3)
put("SM_Propeller", -11.6, 10.65, z=0.2, zone="North")             # on end shafts
put("SM_Propeller", 8.6, 10.65, z=0.2, zone="North")
put("SM_StemExhaust", -10.6, 9.6, z=2.5, zone="Overhead")          # on the stern roof, outside the envelope, vents west
put("SM_Envelope", -1.0, 11.0, z=3.6, zone="Overhead")             # x -10 .. +8, ends narrowed; belly over the apron
put("SM_Gangway", 0.0, 9.15, zone="North")
# gas line on one line y 8.55: tank rack -> pipe -> gate-shaped pipe bridge over the gangway -> fill hose
put("SM_GasTankRack", -13.9, 7.6, zone="North")                     # 2-tier rack of lying tanks (G1 screen N2)
put("SM_GasPipe", -7.05, 8.55, zone="North")                         # x -12.6 .. -1.5
put("SM_GasPipeLink", -12.8, 8.3, zone="North")                     # rack outlet -> pipe start
put("SM_PipeBridgeLeg", -1.35, 8.55, zone="North")                  # passage 2.4 x 2.1 m
put("SM_PipeBridgeLeg", 1.35, 8.55, zone="North")
put("SM_PipeBridgeBeam", 0.0, 8.55, z=2.1, zone="Overhead")
put("SM_FillHose", 1.35, 8.55, z=2.81, zone="Overhead")            # Rev 1: from the flow meter top up to the valve at (1.6, 8.55, ~3.45)
for x in (-11.0, -5.5, 5.5, 9.5):
    put("SM_Bollard", x, 7.4, zone="North")
for x in (-8.5, 3.6):
    put("SM_Capstan", x, 7.6, zone="North")
put("SM_NorthRailing", -8.25, 8.95, zone="North")                  # x -15.4 .. -1.1, closes to the tower plinth
put("SM_NorthRailing", 8.25, 8.95, zone="North")                   # x 1.1 .. 15.4, closes to the crane base; gangway gap between
for x in (-12.0, -6.0, 6.0, 12.0):
    put("SM_CagedLampLow", x, 8.95, zone="North")
put("SM_CraneJib", 14.3, 8.0, z=3.6, zone="Overhead")              # tip at x ~ +12, ~4.0 m
put("SM_CraneLoad", 12.0, 8.0, z=2.0, zone="Overhead")             # netted load 2 .. 3.5 m
put("SM_CraneHookLine", 12.0, 8.0, z=3.5, zone="Overhead")         # hook line load -> jib
put("SM_MooringLines", 0.0, 0.0, zone="Overhead")                   # G2: mesh in world coords (envelope -> tower / bollards)
# steam (G3): exhaust puff west of the stern mouth, stack column (off screen), whistle wisps; no shadows
put("SM_SteamExhaust", -11.0, 9.6, z=3.0, zone="Overhead")
put("SM_SteamStack", -17.2, 8.0, z=14.0, zone="Overhead")
for x, y, z in ((11.4, 14.0, -2.5), (12.4, 15.5, -3.0), (13.8, 16.5, -2.8)):   # right sky gap between propeller, load and jib
    put("SM_GasBuoy", x, y, z=z, zone="Background")
put("SM_DistantAirship", -24.0, 38.0, z=-18.0, zone="Background")  # Rev 1 r3 (QA 2): clear-sky spot (raycast: 0 nearer hits), nose east, tail west  # left sky gap; G3 r2 (QA m3): further away + smaller, ~25 px clear of the stern propeller, ~13 px of the tower on screen

# ---------------------------------------------------------------- West (left)
put("SM_BoilerHouse", -18.4, 6.4, yaw=0, zone="West")            # x -21.2 .. -15.65
put("SM_BoilerStack", -17.2, 8.0, zone="West")
put("SM_BoilerFront", -15.85, 5.4, zone="West")                    # G3 r3 (QA M1): low console spread N-S in front of the gas lamp (x <= -15.36)
# gas tanks moved to the north apron rack (G1 screen N2); y +2 .. +3.5 stays empty or low
put("SM_MooringTower", -17.0, 10.6, zone="West")                  # on the tower plinth (G1 screen V1)
put("SM_TallGasLamp", -15.5, 6.6, zone="West")                    # NW corner, in front of the tank rack (x -15.65 .. -15.35)

# ---------------------------------------------------------------- East (right)
put("SM_CraneBase", 16.6, 8.0, zone="East")
put("SM_CraneWorkLamp", 15.6, 7.0, z=3.0, zone="Overhead")         # gas work lamp on the crane base SW corner
put("SM_CrateStack", 16.4, 5.3, yaw=8, zone="East")
put("SM_Crate", 18.0, 6.2, yaw=-12, zone="East")
put("SM_Barrels", 16.2, 3.7, yaw=-20, zone="East")
put("SM_Winch", 16.1, 2.4, yaw=-30, zone="East")
put("SM_HandCart", 13.4, 7.6, yaw=-10, zone="North")               # on the apron cart route
put("SM_LiftCage", 18.6, 4.2, zone="East")
put("SM_WindMast", 15.6, 6.5, zone="East")                         # on the deck between crates and crane (G1 screen V2)

# ---------------------------------------------------------------- South (camera side, <= 1.1 m)
put("SM_SouthRailing", -6.6, -7.8, zone="South")
put("SM_SouthRailing", 6.6, -7.8, zone="South")
put("SM_PneumaticTube", -6.6, -7.8, zone="South")                   # Rev 1 r3 (QA 5): separate, casts no shadow
put("SM_PneumaticTube", 6.6, -7.8, zone="South")
for x in (-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0):
    put("SM_RailLantern", x, -7.8, zone="South")
for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):                       # plain posts: 2 m post spacing
    put("SM_RailPost", x, -7.8, zone="South")
put("SM_BallastBags", -9.8, -7.17, yaw=4, zone="South")           # front row <= 0.6 m, north face <= -6.8
put("SM_BallastBags", 3.2, -7.17, yaw=-6, zone="South")
put("SM_ToolChest", -5.6, -7.1, yaw=-3, zone="South")
put("SM_HoseReel", 7.0, -7.5, zone="South")                        # 0.9 m: north face -7.275 + 1.34*0.9 = -6.07

# ---------------------------------------------------------------- Revision 1: imagination boost
# User: "니가 어울리는방향으로 추가해서진행해". Zone map note "Revision 1 zone-map additions" in PRODUCTION.md.
# Moving parts sit at their pivot (z = pivot); SteampunkMotion animates them in Unity. Nothing over the arena or in
# the 0.8 m edge band (|x| < 15.3 and |y| < 6.8); south pieces <= 1.1 m with north face + 1.34 h <= -6.05.
# North: glowing-gas line (glass tanks on the rack: steam_props.gas_tank_rack), fly-ball governor on the rack top
put("SM_Governor", -13.9, 7.6, z=2.5, zone="North")
put("SM_GovernorSpin", -13.9, 7.6, z=2.95, zone="Overhead")
for x in (-10.4, -7.0, -3.9):                                        # glass segments between the pipe saddles / flanges
    put("SM_GasGlass", x, 8.55, zone="North")
for x in (-1.35, 1.35):                                              # glass segments on the pipe-bridge legs
    put("SM_GasGlassV", x, 8.55, zone="North")
put("SM_BridgeDial", 0.0, 8.55, z=2.5, zone="Overhead")              # clock-style dial over the gangway, top 3.38 m
put("SM_DialNeedle", 0.0, 8.441, z=3.021, zone="Overhead")           # dial centre + 0.12 along the dial normal
put("SM_FlowMeter", 1.35, 8.55, z=2.46, zone="Overhead")             # on the east leg top; the fill hose leaves at 2.81
put("SM_FlowPaddle", 1.35, 8.55, z=2.635, zone="Overhead")
# armillary sphere under the belly at x -4.0 (rings 2.4..3.6 m; mooring line to bollard -5.5 runs at x -5.0..-5.5)
for prop in ("SM_ArmillaryRod", "SM_ArmillaryRing1", "SM_ArmillaryRing2", "SM_ArmillaryRing3"):
    put(prop, -4.0, 8.3, z=3.0, zone="Overhead")
# gondola drive train (shaft y 9.35, z 2.05) + three turning gears; the 4-blade propellers spin on the end shafts
put("SM_GondolaDrive", -1.5, 10.65, zone="North")
for x, side in ((-8.0, -1), (-5.85, 1), (4.5, -1)):                 # -5.85: between two cabin windows, clear of the armillary
    put("SM_GondolaGear", x, 9.205, z=2.05, zone="North")
    put("SM_GondolaPinion", x + side * 0.58, 9.205, z=2.05, zone="North")   # Rev 1 r3 (QA 1): pinion BESIDE the gear (east-west mesh)
put("SM_PropellerBlades", -11.55, 10.65, z=1.3, zone="North")
put("SM_PropellerBlades", 8.65, 10.65, z=1.3, zone="North")
for x in (-8.5, 3.6):                                                # flywheels over the capstans
    put("SM_CapstanFlywheel", x, 7.6, z=1.05, zone="North")
# cold gas lanterns under the belly (bottom 2.9 m); x moved off the mooring lines (x -5.0..-5.5 and +5.0..+5.3)
# and to where the belly really is overhead (it narrows toward the ends)
for x, y in ((-7.0, 8.3), (-2.4, 7.9), (2.2, 7.9), (6.6, 8.3)):    # Rev 1 r3 (QA 9): even ~4.5 m spacing; clear of mooring lines, gear pairs, armillary, fill hose
    put("SM_EnvelopeLantern", x, y, z=2.9, zone="Overhead")
# West: signal lamp on a bracket off the tower's SE leg (top 3.22 m, slow fade) + semaphore; steam calliope puffs
put("SM_SignalLamp", -15.2, 9.6, z=2.6, zone="West")
put("SM_SemaphoreMast", -15.3, 9.2, zone="West")
put("SM_SemaphoreArm", -15.3, 9.13, z=2.95, zone="West")
put("SM_SemaphoreArm", -15.3, 9.13, z=2.3, zone="West")
for k in (2, 4, 6):                                                  # over calliope pipes 3, 5, 7 (steam_props.boiler_front, Rev 1 r1)
    put("SM_CalliopePuff", -15.53, 5.4 - 0.45 + k * 0.066, z=0.55 + 0.8 + k * 0.083 + 0.12, zone="West")
# East: crane gear wheel (x 15.4..16.8, faces south, 2.5 cm north of the wind mast), copper airship vane
put("SM_CraneBigGear", 16.1, 6.8, z=1.3, zone="East")
put("SM_WindVane", 15.6, 6.5, yaw=180, z=2.75, zone="East")        # Rev 1 r3 (QA 4): nose west, body inside the screen, side profile to the camera
# South: pneumatic-tube receivers, capsules (slide <= 1 m/s), engine telegraph (no safety valves: bottom row crowding)
for x in (-11.0, 11.0):
    put("SM_TubeReceiver", x, -7.5, zone="South")
put("SM_TubeCapsule", -10.6, -7.8, z=0.75, zone="South")         # Rev 1 r1: the tube rides at z 0.75, under the top rail
put("SM_TubeCapsule", 10.6, -7.8, z=0.75, zone="South")
put("SM_Telegraph", -1.0, -7.59, zone="South")
put("SM_TelegraphLever", -0.76, -7.59, z=0.66, zone="South")       # east-side lever (top 1.02 m, north face -7.575)
