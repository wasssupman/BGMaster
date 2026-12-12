using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// CityDream's own shadow distance (user 2026-12-12 "ㄱㄱ": the shadows of the 12-11 shadow test belong to the scene, and
// the game follows the scene). The iso camera stands 72.5 m from the 29 x 12 board, so the visible floor lies 60-89 m deep,
// past the shared pipeline's 50 m (PC_RPAsset, every theme): at 50 m no cast shadow reaches the frame. This camera, and the
// Scene view while this scene is active, draw with `distance`; the game puts the same value on the map
// (MapCameraSettings.shadowDistance). The pipeline asset changes only while such a camera renders and is put back right
// after, never marked dirty or saved.
[ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(Camera))]
public sealed class CityDreamShadowDistance : MonoBehaviour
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
