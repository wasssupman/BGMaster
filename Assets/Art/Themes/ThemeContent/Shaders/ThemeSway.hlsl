#ifndef THEME_SWAY_INCLUDED
#define THEME_SWAY_INCLUDED

// Vertex motion. Every pass runs the same displacement so shadows and outlines stay attached.
//  * Sway: vertex colour "Sway" authored in Blender (fest_kit.Prop.swaying):
//      r = weight (0 at the hang point / root), g = phase, b = 0 slow pendulum .. 1 fast flutter.
//    Needs _SwayAmount, _FlutterAmount and _Wind (xz direction) in the including shader's UnityPerMaterial CBUFFER.
//    Meshes WITHOUT vertex colour read white (weight 1): set both amounts to 0 on their materials.
//  * Bob: a floating loop for the game's map themes, which carry no scripts. _Bob x = metres (0 = off), y = period (s);
//    the phase comes from the object's position. _LoopAfterEntrance holds it still until the theme's entrance has
//    settled (_ThemeStageSettledTime, set by ThemeStage), so a part that also flies in starts bobbing once it is still.
//    Needs _Bob and _LoopAfterEntrance in the UnityPerMaterial CBUFFER.
float _ThemeStageSettledTime;   // ThemeStage: Time.timeSinceLevelLoad when the entrance settled, 1e9 while it runs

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

// 0 while the theme's entrance runs, easing to 1 over a second once it settles (_LoopAfterEntrance), else 1
float ThemeLoopWeight()
{
    return _LoopAfterEntrance > 0.5 ? saturate(_Time.y - _ThemeStageSettledTime) : 1.0;
}

float3 ThemeBob(float3 positionWS)
{
    float3 origin = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
    float phase = frac(dot(origin, float3(0.131, 0.071, 0.317))) * 6.2831853;
    positionWS.y += _Bob.x * sin(_Time.y * 6.2831853 / max(_Bob.y, 0.1) + phase) * ThemeLoopWeight();
    return positionWS;
}

float3 ThemeMove(float3 positionWS, half4 color) { return ThemeBob(ThemeSway(positionWS, color)); }

#endif
