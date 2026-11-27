using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

// Builds Assets/Scenes/StreetFestival.unity from the Blender export:
//   Props/*.fbx (one prop each, LGT_* sockets) + FestivalLayout.json (placements in Unity space).
// The build itself is shared by every theme (Assets/Art/Themes/Editor/ThemeSceneBuilder.cs); this file only holds
// the street festival's settings. Prefabs/, the scene, materials and FestivalVolume are generated output.
// Menu: BGMaster/Street Festival/Rebuild Scene. Batch: -executeMethod StreetFestivalBuilder.BuildFromCommandLine
public static class StreetFestivalBuilder
{
    const string ScenePath = "Assets/Scenes/StreetFestival.unity";

    static ThemeSceneBuilder.LightSpec L(float r, float g, float b, float range, float intensity) =>
        new() { color = new Color(r, g, b), range = range, intensity = intensity };

    public static readonly ThemeSceneBuilder.Theme Theme = new()
    {
        Key = "StreetFestival", Title = "Street Festival", Root = "Assets/Art/StreetFestival", ScenePath = ScenePath,
        LayoutFile = "FestivalLayout.json", RendersDir = Path.Combine("ArtSource", "StreetFestival", "Renders"),
        ColorsMat = "FestivalColors", GlowMat = "FestivalGlow", PlazaMat = "FestivalPlaza", StreetMat = "FestivalStreet",
        ConfettiMat = "FestivalConfetti", MotesMat = "FestivalMotes", InkMat = "FestivalInk", VolumeAsset = "FestivalVolume",
        ColorsTex = "FestivalColors", PlazaTex = "FestivalPlaza", StreetTex = "FestivalStreet",
        Lights = new Dictionary<string, ThemeSceneBuilder.LightSpec>
        {
            ["Lantern"] = L(1f, .66f, .38f, 4.2f, 1.4f),
            ["Big"] = L(1f, .62f, .34f, 6.5f, 2.0f),
            ["Crystal"] = L(.72f, .55f, 1f, 3.4f, 1.6f),
            ["Window"] = L(1f, .72f, .46f, 3.0f, 1.0f),
            ["String"] = L(1f, .68f, .40f, 3.2f, 0.8f),
        },
        DefaultLight = "Lantern",
        Ambient = new Color(.16f, .12f, .26f), Background = new Color(.07f, .05f, .13f),
        KeyColor = new Color(.80f, .78f, 1f), KeyIntensity = 1.0f, KeyDirection = new Vector3(-.42f, -.66f, -.62f),
        Shade = new Color(.34f, .29f, .56f), Mid = new Color(.64f, .60f, .86f), Sun = new Color(1f, .96f, .92f),
        StreetSun = new Color(.90f, .86f, .88f),
        BloomThreshold = 1.1f, BloomIntensity = .7f, BloomScatter = .62f, BloomTint = new Color(1f, .82f, .62f),
        VignetteIntensity = .36f, VignetteSmoothness = .48f, VignetteColor = new Color(.08f, .02f, .13f),
        Contrast = 8f, PostSaturation = 15f,
        CelShader = "BGMaster/Theme Cel",   // Revision 5 (2026-11-27): shared cel shader, same picture
        ConfettiColors = new Color[]
        {
            new(.86f, .18f, .24f), new(.97f, .77f, .26f), new(.13f, .60f, .62f), new(.96f, .57f, .69f),
            new(.99f, .93f, .77f), new(.67f, .57f, .85f), new(.98f, .56f, .16f),
        },
        MotesName = "Lantern Motes", MoteA = new Color(1f, .72f, .38f), MoteB = new Color(1f, .52f, .22f),
        InkColor = new Color(.085f, .045f, .14f, 1f), InkWidth = 2.65f, InkCrease = .62f,
        NoShadow = new HashSet<string> { "SM_StreetGround", "SM_ConfettiPatch" },
        BoundsLog = new[] { "SM_FoodStall_A", "SM_FestivalGate", "SM_LanternPost", "SM_ArenaFloor" },
        ArenaName = "Battle Festival 29 x 12", KeyLightName = "Dusk Light", PostName = "Festival Post",
    };

    [MenuItem("BGMaster/Street Festival/Rebuild Scene")]
    public static void Build() => ThemeSceneBuilder.Build(Theme);

    // Launch target for opening the editor straight onto the festival: -executeMethod StreetFestivalBuilder.OpenInEditor
    [MenuItem("BGMaster/Street Festival/Open Scene")]
    public static void OpenInEditor() => ThemeSceneBuilder.OpenInEditor(Theme);

    // -executeMethod StreetFestivalBuilder.PlayInEditor : open the festival and enter Play mode
    public static void PlayInEditor()
    {
        OpenInEditor();
        EditorApplication.delayCall += () => EditorApplication.isPlaying = true;
    }

    public static void BuildFromCommandLine() => ThemeSceneBuilder.BuildFromCommandLine(Theme);
}
