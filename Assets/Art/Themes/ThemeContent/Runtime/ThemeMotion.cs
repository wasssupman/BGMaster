using UnityEngine;

namespace Somnia.Features.Map.ThemeContent
{
    /// <summary>
    /// One looping motion of a theme part, for what the shared shaders cannot do (leaf sway, the floating bob and the
    /// glow pulse stay in the shader: cheaper on mobile). Replaces the per-theme SkyIslandMotion, ModernCityMotion,
    /// SteampunkMotion. A fixed set of modes; a new mode is a new ThemeContent version.
    /// Put it on its own anchor, never on a transform the entrance Timeline animates. With <see cref="afterEntrance"/>
    /// it rests until the theme's <see cref="ThemeStage"/> has settled, then eases in over one second.
    /// Time base: Time.timeSinceLevelLoad (the shaders' _Time.y). <see cref="Apply"/> poses any moment for authoring
    /// captures; <see cref="Restore"/> puts the saved pose back.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class ThemeMotion : MonoBehaviour
    {
        public enum Mode
        {
            Spin,           // turn about axis at speed deg/s
            Swing,          // rest most of the period, ease out by amplitude deg, hold, ease back
            Wobble,         // continuous sine swing of amplitude deg
            Bob,            // up and down by amplitude m
            Pulse,          // scale breathes by amplitude (fraction)
            Drift,          // sine translation by offset (local)
            Scroll,         // travel along local x at speed m/s, wrapping between from and to
            Slide,          // travel offset at speed m/s, pause `period` s at both ends
            Puff,           // short scale burst once per period (min..max), hold = burst length
            Blink,          // renderers on for duty of every period
            Pass,           // travel local x from..to in `travel` s, then wait until the next period
            PropertyPulse,  // a material float (property) between min..max x its value, sine over the period
        }

        public Mode mode;
        public Vector3 axis = Vector3.up;
        public float speed = 20f;
        public float amplitude = 30f;
        public float period = 6f;
        [Range(0, 1)] public float phase;
        [Range(0, 1)] public float hold = .35f;
        public float min = .3f, max = .6f;
        public Vector3 offset;
        public float from = -80f, to = 80f, travel = 8f;
        [Range(0, 1)] public float duty = .5f;
        public string property = "_Glow";
        [Tooltip("Rest until the theme's entrance has settled, then ease in over one second.")]
        public bool afterEntrance;

        private Vector3 p0, s0;
        private Quaternion r0;
        private Renderer[] renderers;
        private MaterialPropertyBlock block;
        private int propertyId, slot = -1;
        private float value0;
        private ThemeStage stage;
        private bool ready;

        private void Init()
        {
            if (ready) return;
            ready = true;
            p0 = transform.localPosition;
            r0 = transform.localRotation;
            s0 = transform.localScale;
            stage = GetComponentInParent<ThemeStage>();
            if (mode == Mode.Blink) renderers = GetComponentsInChildren<Renderer>(true);
            if (mode != Mode.PropertyPulse) return;
            renderers = GetComponentsInChildren<Renderer>(true);
            propertyId = Shader.PropertyToID(property);
            block = new MaterialPropertyBlock();
            if (renderers.Length == 0) return;
            var mats = renderers[0].sharedMaterials;
            for (int i = 0; i < mats.Length; i++)
                if (mats[i] != null && mats[i].HasProperty(propertyId)) { slot = i; value0 = mats[i].GetFloat(propertyId); break; }
        }

        private void OnEnable() => Init();

        private void Update()
        {
            if (Application.isPlaying) Apply(Time.timeSinceLevelLoad);
        }

        private float Weight(float t)
        {
            if (!afterEntrance || stage == null) return 1f;
            if (!stage.Settled) return 0f;
            return Mathf.Clamp01(t - stage.SettledAt);
        }

        private static float Ease(float x) => x * x * (3f - 2f * x);

        private float Step(float f)
        {
            float move = .12f, start = .5f - hold * .5f - move, end = .5f + hold * .5f;
            if (f < start || f > end + move) return 0f;
            if (f < start + move) return Ease((f - start) / move);
            if (f <= end) return 1f;
            return 1f - Ease((f - end) / move);
        }

        /// <summary>Pose the part as the game shows it at time t (seconds since the level loaded).</summary>
        public void Apply(float t)
        {
            Init();
            float w = Weight(t);
            float f = Mathf.Repeat(t / Mathf.Max(.01f, period) + phase, 1f);
            float sine = Mathf.Sin(f * Mathf.PI * 2f);
            switch (mode)
            {
                case Mode.Spin:
                    transform.localRotation = r0 * Quaternion.AngleAxis((speed * t + phase * 360f) * w, axis);
                    break;
                case Mode.Swing:
                    transform.localRotation = r0 * Quaternion.AngleAxis(amplitude * Step(f) * w, axis);
                    break;
                case Mode.Wobble:
                    transform.localRotation = r0 * Quaternion.AngleAxis((amplitude * sine + amplitude * .08f * Mathf.Sin(t * 23f)) * w, axis);
                    break;
                case Mode.Bob:
                    transform.localPosition = p0 + Vector3.up * (amplitude * sine * w);
                    break;
                case Mode.Pulse:
                    transform.localScale = s0 * (1f + amplitude * sine * w);
                    break;
                case Mode.Drift:
                    transform.localPosition = p0 + offset * (sine * w);
                    break;
                case Mode.Scroll:
                {
                    var p = p0;
                    p.x = from + Mathf.Repeat(p0.x - from + speed * t * w, to - from);
                    transform.localPosition = p;
                    break;
                }
                case Mode.Slide:
                {
                    float move = offset.magnitude / Mathf.Max(.01f, speed), pause = Mathf.Max(0f, period);
                    float cycle = 2f * (move + pause), u = Mathf.Repeat(t + phase * cycle, cycle), a;
                    if (u < pause) a = 0f;
                    else if (u < pause + move) a = Ease((u - pause) / move);
                    else if (u < 2f * pause + move) a = 1f;
                    else a = 1f - Ease((u - 2f * pause - move) / move);
                    transform.localPosition = p0 + offset * (a * w);
                    break;
                }
                case Mode.Puff:
                {
                    float burst = Mathf.Clamp(hold, .02f, 1f);
                    float b = (f < burst ? Mathf.Sin(f / burst * Mathf.PI) : 0f) * w;
                    transform.localScale = s0 * Mathf.Lerp(min, max, b);   // rests at min (as SteampunkMotion did)
                    transform.localPosition = p0 + Vector3.up * (.12f * b);
                    break;
                }
                case Mode.Blink:
                {
                    bool on = w < 1f || f < duty;
                    foreach (var r in renderers) if (r != null) r.enabled = on;
                    break;
                }
                case Mode.Pass:
                {
                    float k = Mathf.Clamp01(f * period / Mathf.Max(.01f, travel));
                    var p = p0;
                    p.x = Mathf.Lerp(from, to, k);
                    transform.localPosition = w < 1f ? p0 : p;
                    break;
                }
                case Mode.PropertyPulse:
                {
                    if (slot < 0) return;
                    float k = Mathf.Lerp(1f, Mathf.Lerp(min, max, .5f + .5f * sine), w);
                    foreach (var r in renderers)
                    {
                        if (r == null) continue;
                        r.GetPropertyBlock(block, slot);
                        block.SetFloat(propertyId, value0 * k);
                        r.SetPropertyBlock(block, slot);
                    }
                    break;
                }
            }
        }

        /// <summary>Put the saved pose back (authoring captures).</summary>
        public void Restore()
        {
            if (!ready) return;
            transform.localPosition = p0;
            transform.localRotation = r0;
            transform.localScale = s0;
            if (renderers != null)
                foreach (var r in renderers)
                {
                    if (r == null) continue;
                    if (mode == Mode.Blink) r.enabled = true;
                    if (mode == Mode.PropertyPulse && slot >= 0) { block.Clear(); r.SetPropertyBlock(block, slot); }
                }
            ready = false;
        }
    }
}
