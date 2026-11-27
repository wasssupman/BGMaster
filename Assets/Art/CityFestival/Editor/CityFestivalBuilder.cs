using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

// Builds Assets/Scenes/CityFestival.unity ("Neon Block Party") from the Blender export of
// ArtSource/CityFestival (city_scene.py): Props/*.fbx + CityLayout.json, through the shared ThemeSceneBuilder.
// Brief, gate log and evidence: ArtSource/CityFestival/PRODUCTION.md.
// Menu: BGMaster/City Festival/Rebuild Scene. Batch: -executeMethod CityFestivalBuilder.BuildFromCommandLine
public static class CityFestivalBuilder
{
    static ThemeSceneBuilder.LightSpec L(float r, float g, float b, float range, float intensity) =>
        new() { color = new Color(r, g, b), range = range, intensity = intensity };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "CityFestival", Title = "City Festival", Root = "Assets/Art/CityFestival", ScenePath = "Assets/Scenes/CityFestival.unity",
        LayoutFile = "CityLayout.json", RendersDir = Path.Combine("ArtSource", "CityFestival", "Renders"),
        ColorsMat = "MAT_City_Colors", GlowMat = "MAT_City_Glow", PlazaMat = "MAT_City_Plaza", StreetMat = "MAT_City_Street",
        GlowSoftMat = "MAT_City_GlowSoft",                 // bulbs: glow without an ink ring
        ConfettiMat = "MAT_City_Confetti", MotesMat = "MAT_City_Motes", InkMat = "MAT_City_Ink", VolumeAsset = "CityVolume",
        ColorsTex = "T_CityColors_BC", PlazaTex = "T_CityPlaza_BC", StreetTex = "T_CityStreet_BC",
        // socket kinds written by city_props.py (LGT_<Kind>_nn); every one sits on a visible fixture
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lamp"] = L(.86f, .92f, 1f, 7.0f, 1.5f),          // LED street lamp heads
            ["Window"] = L(1f, .74f, .48f, 3.2f, 1.0f),        // lit shop windows, truck hatches, vending fronts
            ["Neon"] = L(1f, .40f, .75f, 3.0f, 1.1f),          // shop signs
            ["NeonPink"] = L(1f, .36f, .72f, 3.5f, 1.3f),
            ["NeonCyan"] = L(.36f, .90f, 1f, 3.5f, 1.3f),
            ["StagePink"] = L(1f, .36f, .80f, 6.0f, 2.0f),     // stage cans
            ["StageCyan"] = L(.36f, .86f, 1f, 6.0f, 2.0f),
            ["Bulb"] = L(1f, .72f, .42f, 3.2f, 0.8f),          // bulb strings, tent bulbs
        },
        DefaultLight = "Window",
        Ambient = new Color(.10f, .13f, .26f), Background = new Color(.05f, .06f, .14f),
        // blue hour key from behind the camera (same direction as the street festival: fest_kit's face culling)
        KeyColor = new Color(.66f, .74f, 1f), KeyIntensity = .85f, KeyDirection = new Vector3(-.42f, -.66f, -.62f),
        // rim: the lit storefront block behind the arena (Blender LGT_Rim_Storefronts), no shadows
        Rim = true, RimColor = new Color(1f, .72f, .55f), RimIntensity = .3f, RimDirection = new Vector3(-.15f, -.5f, .85f),
        Shade = new Color(.30f, .34f, .62f), Mid = new Color(.62f, .68f, .95f), Sun = new Color(1f, .98f, .96f),
        StreetSun = new Color(.90f, .90f, .96f),
        Glow = 2.6f, Flicker = .05f, LightFlicker = .05f,                 // LEDs and neon: barely any flicker
        BloomThreshold = 1.0f, BloomIntensity = .85f, BloomScatter = .6f, BloomTint = new Color(.86f, .82f, 1f),
        VignetteIntensity = .34f, VignetteSmoothness = .5f, VignetteColor = new Color(.03f, .04f, .12f),
        Contrast = 10f, PostSaturation = 18f,
        CelShader = "BGMaster/Theme Cel",   // Revision 6 (2026-11-27): shared cel shader, same picture
        ConfettiColors = new Color[]
        {
            new(.95f, .30f, .58f), new(.18f, .78f, .86f), new(.98f, .84f, .26f), new(.52f, .34f, .80f),
            new(.97f, .47f, .12f), new(.95f, .95f, .92f),
        },
        ConfettiRate = 12f,
        MotesName = "Neon Motes", MoteA = new Color(.40f, .90f, 1f), MoteB = new Color(1f, .42f, .78f), MoteBoost = 2.4f,
        InkColor = new Color(.05f, .05f, .13f, 1f), InkWidth = 2.65f, InkCrease = .6f,
        NoShadow = new HashSet<string> { "SM_StreetGround", "SM_LitterPatch" },
        BoundsLog = new[] { "SM_ExitArch", "SM_FoodTruck_A", "SM_StreetLamp", "SM_ArenaFloor" },
        ArenaName = "Battle Block Party 29 x 12", KeyLightName = "Blue Hour Key", PostName = "City Festival Post",
    };

    [MenuItem("BGMaster/City Festival/Rebuild Scene")]
    public static void Build() => ThemeSceneBuilder.Build(Theme);

    [MenuItem("BGMaster/City Festival/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    public static void BuildFromCommandLine() => ThemeSceneBuilder.BuildFromCommandLine(Theme);
}
