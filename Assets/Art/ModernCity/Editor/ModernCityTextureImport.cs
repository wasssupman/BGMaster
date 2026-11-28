using UnityEditor;

// ModernCity textures are Codex paintings up to 2048 px (project rule: painted textures per asset, up to 2k).
// The shared builder imports ExtraMaterials textures at 1024; this theme-local hook keeps this theme's sheets at 2048
// and sets the repeating ground tiles to Repeat. Only paths under Assets/Art/ModernCity/Textures are touched.
class ModernCityTextureImport : AssetPostprocessor
{
    const string Dir = "Assets/Art/ModernCity/Textures/";

    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith(Dir)) return;
        var ti = (TextureImporter)assetImporter;
        ti.maxTextureSize = 2048;
        ti.wrapMode = assetPath.EndsWith("Tile.png") ? UnityEngine.TextureWrapMode.Repeat : UnityEngine.TextureWrapMode.Clamp;
    }
}
