using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// A theme scene's own shadow distance (user 2026-12-12: the shadows the user saw belong to the scene, and the game follows
// the scene; CityDream first, made shared the same day, user "ㄱㄱ 1,2 권장대로 진행해"). URP draws cast shadows only up to
// the shadow distance in view depth, and an iso camera sees the floor far past the shared pipeline's 50 m (PC_RPAsset,
// GameMirror): at 50 m no cast shadow reaches its frame. The theme builder puts this on the scene's camera with
// ThemeStageKit.ShadowDistanceFor(composition) (CityDream 29 x 12: 100 m); the game build captures and the game map
// (MapCameraSettings.shadowDistance) use the same value. This camera, and the Scene view while this scene is active,
// draw with `distance`; the pipeline asset changes only while such a camera renders and is put back right after, never
// marked dirty or saved. BGMaster only: it does not go to the game (not in ThemeContent).
[ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(Camera))]
public sealed class ThemeShadowDistance : MonoBehaviour
{
    public float distance = 100f;
    private Camera targetCamera;
    private float? before;

    private void OnEnable()
    {
        targetCamera = GetComponent<Camera>();
        RenderPipelineManager.beginCameraRendering += Begin;
        RenderPipelineManager.endCameraRendering += End;
    }

    private void OnDisable()
    {
        RenderPipelineManager.beginCameraRendering -= Begin;
        RenderPipelineManager.endCameraRendering -= End;
        Restore();
    }

    private void Begin(ScriptableRenderContext context, Camera camera)
    {
        bool sceneView = camera.cameraType == CameraType.SceneView && SceneManager.GetActiveScene() == gameObject.scene;
        if ((camera != targetCamera && !sceneView) || UniversalRenderPipeline.asset is not { } urp) return;
        before ??= urp.shadowDistance;
        urp.shadowDistance = distance;
    }

    private void End(ScriptableRenderContext context, Camera camera) => Restore();

    private void Restore()
    {
        if (before is not float d || UniversalRenderPipeline.asset is not { } urp) return;
        urp.shadowDistance = d;
        before = null;
    }
}
