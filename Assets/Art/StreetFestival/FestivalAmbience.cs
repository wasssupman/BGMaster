using UnityEngine;

// Play-mode life for the street festival: every lantern light breathes like a candle flame.
// (Lantern/flag sway lives in the Festival shaders; confetti and motes are particle systems.)
[DisallowMultipleComponent]
public sealed class FestivalAmbience : MonoBehaviour
{
    [SerializeField, Range(0f, 0.5f)] float flicker = 0.14f;
    [SerializeField, Min(0f)] float speed = 2.4f;

    Light[] lanterns;
    float[] baseIntensity;
    float[] seeds;

    void OnEnable()
    {
        var all = GetComponentsInChildren<Light>(true);
        int n = 0;
        foreach (var l in all) if (l.type == LightType.Point) n++;
        lanterns = new Light[n];
        baseIntensity = new float[n];
        seeds = new float[n];
        int i = 0;
        foreach (var l in all)
        {
            if (l.type != LightType.Point) continue;
            lanterns[i] = l;
            baseIntensity[i] = l.intensity;
            seeds[i] = Random.value * 100f;
            i++;
        }
    }

    void OnDisable()
    {
        if (lanterns == null) return;
        for (int i = 0; i < lanterns.Length; i++)
            if (lanterns[i]) lanterns[i].intensity = baseIntensity[i];
    }

    void Update()
    {
        float t = Time.time * speed;
        for (int i = 0; i < lanterns.Length; i++)
        {
            float n = Mathf.PerlinNoise(seeds[i], t) * 2f - 1f;
            float quick = Mathf.Sin(t * 7.3f + seeds[i]) * 0.25f;
            lanterns[i].intensity = baseIntensity[i] * (1f + flicker * (n + quick));
        }
    }
}
