#ifndef THEME_SWAY_INCLUDED
#define THEME_SWAY_INCLUDED

// Vertex colour "Sway" authored in Blender (fest_kit.Prop.swaying):
//   r = weight (0 at the hang point / root), g = phase, b = 0 slow pendulum .. 1 fast flutter.
// Every pass runs the same displacement so shadows and outlines stay attached.
// Needs _SwayAmount, _FlutterAmount and _Wind (xz direction) in the including shader's UnityPerMaterial CBUFFER.
// Meshes WITHOUT vertex colour read white (weight 1): set both amounts to 0 on their materials.
float3 ThemeSway(float3 positionWS, half4 sway)
{
    float t = _Time.y;
    float phase = sway.g * 6.2831853;
    float freq = lerp(1.5, 5.2, sway.b);
    float amount = lerp(_SwayAmount, _FlutterAmount, sway.b) * sway.r;
    float gust = 0.7 + 0.3 * sin(t * 0.43 + positionWS.x * 0.07);
    float2 wind = _Wind.xy;
    float main = sin(t * freq + phase) * gust;
    float side = sin(t * freq * 1.37 + phase * 2.3) * 0.35;
    positionWS.xz += wind * (amount * main) + float2(-wind.y, wind.x) * (amount * side);
    return positionWS;
}

#endif
