using UnityEngine;

// Slow ambient motion for the steampunk dock props (Revision 1, imagination boost; ArtSource/Steampunk/PRODUCTION.md).
// Attached by SteampunkBuilder after the scene build to the moving parts, which the Blender side builds as separate
// props around their pivot (steam_props.SPIN_PROPS). All motion is slow and nothing over the arena moves:
//   Spin      - turn about a local axis at `speed` deg/s (gears, propellers, armillary rings, governor, flywheels)
//   Swing     - now-and-then move: rest most of the cycle, ease out by `amplitude` deg, hold, ease back
//               (semaphore arms, telegraph lever, wind vane); `hold` = fraction of the period spent away from rest
//   Wobble    - small continuous sine swing (dial needle)
//   GlowPulse - fade the Festival Glow submesh between min..max x its material _Glow (gas glass, glowing tanks,
//               signal lamp: >= 3 s, no blinking, no code)
//   Slide     - travel `offset` (local metres) at `speed` m/s, pause at both ends (pneumatic capsules)
//   Puff      - short scale burst once per period, `hold` = burst length (calliope steam; phases: one after another)
//   Drift     - slow sine translation by `offset` (distant airship)
[DisallowMultipleComponent]
public class SteampunkMotion : MonoBehaviour
{
    public enum Mode { Spin, Swing, Wobble, GlowPulse, Slide, Puff, Drift }

    public Mode mode;
    public Vector3 axis = Vector3.up;
    public float speed = 20f;          // Spin: deg/s; Slide: m/s
    public float amplitude = 30f;      // Swing / Wobble: deg
    public float period = 6f;          // seconds per cycle
    [Range(0, 1)] public float phase;  // cycle offset
    [Range(0, 1)] public float hold = .35f;
    public float min = .3f, max = .6f; // GlowPulse multipliers of the material _Glow; Puff scale range
    public Vector3 offset;             // Slide / Drift: local displacement

    Vector3 p0, s0;
    Quaternion r0;
    Renderer rend;
    MaterialPropertyBlock block;
    int glowSlot = -1;
    float glow0;
    bool ready;
    static readonly int GlowId = Shader.PropertyToID("_Glow");

    void Awake() => Init();

    void Init()
    {
        if (ready) return;
        ready = true;
        p0 = transform.localPosition; r0 = transform.localRotation; s0 = transform.localScale;
        if (mode != Mode.GlowPulse) return;
        rend = GetComponentInChildren<Renderer>();
        if (!rend) return;
        var mats = rend.sharedMaterials;
        for (int i = 0; i < mats.Length; i++)
            if (mats[i] && mats[i].shader && mats[i].shader.name.Contains("Glow") && mats[i].HasProperty(GlowId))
            { glowSlot = i; glow0 = mats[i].GetFloat(GlowId); break; }
        block = new MaterialPropertyBlock();
    }

    static float Ease(float x) => x * x * (3f - 2f * x);

    // 0 at rest most of the cycle, eases to 1, holds for `hold` of the period, eases back
    float Step(float f)
    {
        float move = .12f, start = .5f - hold * .5f - move, end = .5f + hold * .5f;
        if (f < start || f > end + move) return 0f;
        if (f < start + move) return Ease((f - start) / move);
        if (f <= end) return 1f;
        return 1f - Ease((f - end) / move);
    }

    void Update() => Apply(Time.time);

    // Editor stills (SteampunkBuilder): pose the part as the game shows it at time t, then Restore() before saving.
    public void Restore()
    {
        if (!ready) return;
        transform.localPosition = p0; transform.localRotation = r0; transform.localScale = s0;
        if (rend && glowSlot >= 0) { block.Clear(); rend.SetPropertyBlock(block, glowSlot); }
        ready = false;
    }

    // probe / evidence: the glow multiplier currently applied (GlowPulse), -1 otherwise
    public float CurrentGlow
    {
        get
        {
            if (mode != Mode.GlowPulse || rend == null || glowSlot < 0) return -1f;
            rend.GetPropertyBlock(block, glowSlot);
            return block.GetFloat(GlowId) / Mathf.Max(.0001f, glow0);
        }
    }

    public void Apply(float t)
    {
        Init();
        float f = Mathf.Repeat(t / Mathf.Max(.01f, period) + phase, 1f);
        switch (mode)
        {
            case Mode.Spin:
                transform.localRotation = r0 * Quaternion.AngleAxis(speed * t + phase * 360f, axis);
                break;
            case Mode.Swing:
                transform.localRotation = r0 * Quaternion.AngleAxis(amplitude * Step(f), axis);
                break;
            case Mode.Wobble:
                transform.localRotation = r0 * Quaternion.AngleAxis(amplitude * Mathf.Sin(f * Mathf.PI * 2f)
                                                                    + amplitude * .08f * Mathf.Sin(t * 23f), axis);
                break;
            case Mode.GlowPulse:
                if (glowSlot < 0) return;
                float k = Mathf.Lerp(min, max, .5f + .5f * Mathf.Sin(f * Mathf.PI * 2f));
                rend.GetPropertyBlock(block, glowSlot);
                block.SetFloat(GlowId, glow0 * k);
                rend.SetPropertyBlock(block, glowSlot);
                break;
            case Mode.Slide:
            {
                float travel = offset.magnitude / Mathf.Max(.01f, speed), pause = Mathf.Max(0f, period);
                float cycle = 2f * (travel + pause), u = Mathf.Repeat(t + phase * cycle, cycle), a;
                if (u < pause) a = 0f;
                else if (u < pause + travel) a = Ease((u - pause) / travel);
                else if (u < 2f * pause + travel) a = 1f;
                else a = 1f - Ease((u - 2f * pause - travel) / travel);
                transform.localPosition = p0 + offset * a;
                break;
            }
            case Mode.Puff:
            {
                float burst = Mathf.Clamp(hold, .02f, 1f);               // burst length as a fraction of the period
                float b = f < burst ? Mathf.Sin(f / burst * Mathf.PI) : 0f;   // one short burst per cycle
                transform.localScale = s0 * Mathf.Lerp(min, max, b);
                transform.localPosition = p0 + Vector3.up * (.12f * b);
                break;
            }
            case Mode.Drift:
                transform.localPosition = p0 + offset * Mathf.Sin(f * Mathf.PI * 2f);
                break;
        }
    }
}
