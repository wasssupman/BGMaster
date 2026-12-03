using UnityEditor;

// SkyIsland textures (DREAM pipeline docx step 03: shared materials, low-res repeating patterns). The shared builder
// imports ExtraMaterials textures at 1024; this theme-local hook keeps the baked island floor at 4096, the repeating
// patterns at 512 with Repeat, and the rest clamped. Only paths under Assets/Art/SkyIsland/Textures are touched.
class SkyIslandTextureImport : AssetPostprocessor
{
    const string Dir = "Assets/Art/SkyIsland/Textures/";
    static readonly string[] Tiles = { "T_SI_Grass", "T_SI_Stone", "T_SI_Path", "T_SI_Plaza", "T_SI_Cliff", "T_SI_Bark",
                                       "T_SI_PropTop" };

    // redo 2026-12-02: the floor bake is 4096 (120 px/m), the stone side pattern 1024 (2 x 2 m), the sky matte 2048
    // polish 1 (user: "퀄업에 집중해. 현재의 과한 로폴리버려도된다"): every repeating pattern 1024 (crisp paintings), the
    // foliage atlas and the trees' own baked barks 2048
    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith(Dir)) return;
        var ti = (TextureImporter)assetImporter;
        string name = System.IO.Path.GetFileNameWithoutExtension(assetPath);
        bool tile = System.Array.IndexOf(Tiles, name) >= 0 || name == "T_SI_PropSide";
        ti.maxTextureSize = name switch
        {
            "T_SI_Ground" => 4096,
            "T_SI_SkyBackdrop" => 2048,
            _ => tile ? 1024 : 2048,
        };
        ti.wrapMode = tile ? UnityEngine.TextureWrapMode.Repeat : UnityEngine.TextureWrapMode.Clamp;
        if (name == "T_SI_Ground") ti.anisoLevel = 8;          // seen at a slant from the battle camera
        if (name == "T_SI_SkyBackdrop") ti.mipmapEnabled = false;
    }
}
