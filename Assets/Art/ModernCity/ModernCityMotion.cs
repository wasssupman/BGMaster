using UnityEngine;

// Looping props of the ModernCity theme (the countdown entrance itself is a Timeline). Runs in play mode on game
// time; Pose(t) lets the editor capture any moment.
//   Blink : the renderer is on for `duty` of every `period` seconds (the walk signal's green figure).
//   Pass  : the object drives along local x from `from` to `to` in `travel` seconds, then waits off screen until the
//           next `period` (a car passing in the far lane).
public sealed class ModernCityMotion : MonoBehaviour
{
    public enum Mode { Blink, Pass }

    public Mode mode;
    public float period = 1f, duty = .5f, phase;
    public float from, to, travel = 8f;

    Renderer[] renderers;
    Vector3 rest;
    bool ready;

    void Init()
    {
        if (ready) return;
        renderers = GetComponentsInChildren<Renderer>(true);
        rest = transform.localPosition;
        ready = true;
    }

    void OnEnable() => Init();

    void Update()
    {
        if (Application.isPlaying) Pose(Time.time);
    }

    public void Pose(float t)
    {
        Init();
        float u = Mathf.Repeat(t / period + phase, 1f);
        switch (mode)
        {
            case Mode.Blink:
                foreach (var r in renderers) r.enabled = u < duty;
                break;
            case Mode.Pass:
                float k = Mathf.Clamp01(u * period / travel);
                var p = rest;
                p.x = Mathf.Lerp(from, to, k);
                transform.localPosition = p;
                break;
        }
    }

    public void Restore()
    {
        Init();
        foreach (var r in renderers) r.enabled = true;
        transform.localPosition = rest;
    }
}
