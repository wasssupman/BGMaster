using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

[ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(Camera))]
public sealed class HarborInkCamera : MonoBehaviour
{
    [SerializeField] private Material ink;
    private Camera targetCamera;
    private InkPass pass;

    private void OnEnable()
    {
        targetCamera = GetComponent<Camera>();
        pass = new InkPass();
        RenderPipelineManager.beginCameraRendering += Enqueue;
    }

    private void OnDisable() => RenderPipelineManager.beginCameraRendering -= Enqueue;

    private void Enqueue(ScriptableRenderContext context, Camera camera)
    {
        bool sceneView = camera.cameraType == CameraType.SceneView &&
                         SceneManager.GetActiveScene() == gameObject.scene;
        if (!ink || (camera != targetCamera && !sceneView)) return;
        pass.Ink = ink;
        var renderer = camera.TryGetComponent<UniversalAdditionalCameraData>(out var data)
            ? data.scriptableRenderer : UniversalRenderPipeline.asset.scriptableRenderer;
        renderer.EnqueuePass(pass);
    }

    private sealed class InkPass : ScriptableRenderPass
    {
        public Material Ink;
        private sealed class DrawData { public Material material; }

        public InkPass()
        {
            renderPassEvent = RenderPassEvent.BeforeRenderingTransparents;
            ConfigureInput(ScriptableRenderPassInput.Depth | ScriptableRenderPassInput.Normal);
        }

        public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
        {
            var resources = frame.Get<UniversalResourceData>();
            if (!resources.cameraDepthTexture.IsValid() || !resources.cameraNormalsTexture.IsValid()) return;
            using var builder = graph.AddRasterRenderPass<DrawData>("Harbor ink contours", out var data);
            data.material = Ink;
            builder.UseTexture(resources.cameraDepthTexture);
            builder.UseTexture(resources.cameraNormalsTexture);
            builder.SetRenderAttachment(resources.activeColorTexture, 0, AccessFlags.ReadWrite);
            builder.SetRenderFunc(static (DrawData d, RasterGraphContext ctx) =>
                ctx.cmd.DrawProcedural(Matrix4x4.identity, d.material, 0, MeshTopology.Triangles, 3, 1));
        }
    }
}
