using UnityEngine;

// Looping props of the SkyIsland theme (the countdown entrance itself is a Timeline, SkyIslandEntrance). Runs in play
// mode on scene time; Pose(t) lets the editor capture any moment.
//   Bob   : floats up and down by `amplitude` m every `period` s (floating rocks; bridge slabs once they lock in,
//           from `startAfter` s on, easing in over one second).
//   Pulse : scale breathes by `amplitude` and the optional light brightens with it (the sculptures' glow cores).
//   Drift : slides along local x at `speed` m/s, wrapping between `from` and `to` (clouds below the island).
public sealed class SkyIslandMotion : MonoBehaviour
{
    public enum Mode { Bob, Pulse, Drift }

    public Mode mode;
    public float period = 6f, amplitude = .25f, phase, startAfter;
    public float from = -80f, to = 80f, speed = .25f;
    public Light glowLight;
    public float lightBase = 1f;

    Vector3 rest, restScale;
    bool ready;

    void Init()
    {
        if (ready) return;
        rest = transform.localPosition;
        restScale = transform.localScale;
        ready = true;
    }

    void OnEnable() => Init();

    void Update()
    {
        if (Application.isPlaying) Pose(Time.timeSinceLevelLoad);
    }

    public void Pose(float t)
    {
        Init();
        float w = Mathf.Clamp01(t - startAfter);
        float s = Mathf.Sin((t / period + phase) * Mathf.PI * 2f);
        switch (mode)
        {
            case Mode.Bob:
                transform.localPosition = rest + Vector3.up * (amplitude * s * w);
                break;
            case Mode.Pulse:
                transform.localScale = restScale * (1f + amplitude * s * w);
                if (glowLight) glowLight.intensity = lightBase * (1f + .35f * s * w);
                break;
            case Mode.Drift:
                var p = rest;
                p.x = from + Mathf.Repeat(rest.x - from + speed * t, to - from);
                transform.localPosition = p;
                break;
        }
    }

    public void Restore()
    {
        Init();
        transform.localPosition = rest;
        transform.localScale = restScale;
        if (glowLight) glowLight.intensity = lightBase;
    }
}
