using UnityEngine;

// Looping ambient motion for the CartoonSubway props (user 2026-11-28: "다른 프랍들의 연출은 루프되는 구조").
// Attached by CartoonSubwayBuilder after the scene build. Every mode is a pure function of time, so it loops forever
// and can be posed for captures (PoseAll). Runs after FestivalAmbience (which rewrites every point light's intensity
// each frame), so the lights handled here keep their own pattern.
//   Swing     - small pendulum about `axis` through the local `pivot` (hanging boards, fixtures, exit sign, and the
//               fixture hanging from one snapped rod)
//   Flicker   - a tired tube: on, with short irregular drop-outs (light + the glow tube on the same object)
//   Dead      - a dying tube: mostly off, with short stuttering bursts
//   Pulse     - slow breathing of a light (vending machines)
[DefaultExecutionOrder(100)]
[DisallowMultipleComponent]
public class SubwayLoop : MonoBehaviour
{
    public enum Mode { Swing, Flicker, Dead, Pulse }

    public Mode mode;
    public Vector3 axis = Vector3.left;   // local
    public Vector3 pivot;                 // local
    public float amplitude = 1.5f;        // Swing: degrees; Pulse: fraction
    public float period = 4f;             // seconds
    [Range(0, 1)] public float phase;
    public Light lamp;                    // Flicker / Dead / Pulse
    public Renderer glowRenderer;         // Flicker / Dead: the mesh whose glow tube dims with the light (optional)

    Vector3 p0;
    Quaternion r0;
    float i0, glow0 = 2.2f;
    Renderer rend;
    MaterialPropertyBlock block;
    bool ready;
    static readonly int GlowId = Shader.PropertyToID("_Glow");

    void Init()
    {
        if (ready) return;
        p0 = transform.localPosition;
        r0 = transform.localRotation;
        if (lamp) i0 = lamp.intensity;
        rend = glowRenderer;
        if (rend)
            foreach (var m in rend.sharedMaterials)
                if (m && m.HasProperty(GlowId)) { glow0 = m.GetFloat(GlowId); break; }
        block = new MaterialPropertyBlock();
        ready = true;
    }

    void Awake() => Init();

    void Update()
    {
        if (Application.isPlaying) Apply(Time.time);
    }

    // brightness 0..1 of a tube at time t (deterministic, loops every `period`)
    float Tube(float t, bool dead)
    {
        float u = Mathf.Repeat(t / period + phase, 1f);
        float h(float x) => Mathf.Repeat(Mathf.Sin(x * 127.1f + phase * 311.7f) * 43758.5453f, 1f);
        int slot = Mathf.FloorToInt(u * 24f);                  // 24 slots per cycle
        float r = h(slot);
        if (!dead) return r < .12f ? .15f + .3f * h(slot + 50) : 1f;   // ~1 in 8 slots drops out
        bool burst = u > .62f && u < .78f;                     // one stuttering burst per cycle
        return burst && r > .35f ? .9f : .04f;
    }

    public void Apply(float t)
    {
        Init();
        switch (mode)
        {
            case Mode.Swing:
            {
                float a = amplitude * Mathf.Sin((t / period + phase) * Mathf.PI * 2f);
                var q = Quaternion.AngleAxis(a, axis);
                transform.localRotation = r0 * q;
                transform.localPosition = p0 + r0 * (pivot - q * pivot);
                break;
            }
            case Mode.Flicker:
            case Mode.Dead:
            {
                float k = Tube(t, mode == Mode.Dead);
                if (lamp) lamp.intensity = i0 * k;
                if (rend)
                {
                    rend.GetPropertyBlock(block);
                    block.SetFloat(GlowId, glow0 * Mathf.Lerp(.25f, 1f, k));
                    rend.SetPropertyBlock(block);
                }
                break;
            }
            case Mode.Pulse:
                if (lamp) lamp.intensity = i0 * (1f + amplitude * Mathf.Sin((t / period + phase) * Mathf.PI * 2f));
                break;
        }
    }

    public void Restore()
    {
        if (!ready) return;
        transform.localPosition = p0;
        transform.localRotation = r0;
        if (lamp) lamp.intensity = i0;
        if (rend) rend.SetPropertyBlock(null);
    }

    public static void PoseAll(float t)
    {
        foreach (var l in Object.FindObjectsByType<SubwayLoop>(FindObjectsInactive.Exclude)) l.Apply(t);
    }

    public static void RestoreAll()
    {
        foreach (var l in Object.FindObjectsByType<SubwayLoop>(FindObjectsInactive.Exclude)) l.Restore();
    }
}
