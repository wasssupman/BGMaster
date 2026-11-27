#ifndef THEME_PASSES_INCLUDED
#define THEME_PASSES_INCLUDED

// Shadow / depth / depth-normal passes for Theme Cel. Same CBUFFER as the forward pass (SRP Batcher friendly)
// and the same sway, so moving parts keep their shadows and outlines.
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
#include "ThemeSway.hlsl"
#include "ThemeSurface.hlsl"

float3 _LightDirection;
float3 _LightPosition;

struct ThemePassAttributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; half4 color : COLOR; };
struct ThemeDepthVaryings { float4 positionCS : SV_POSITION; half3 normalWS : TEXCOORD0; float3 positionWS : TEXCOORD1; half smoothPart : TEXCOORD2; };

float4 ThemeShadowVert(ThemePassAttributes v) : SV_POSITION
{
    float3 positionWS = ThemeSway(TransformObjectToWorld(v.positionOS.xyz), v.color);
    float3 normalWS = TransformObjectToWorldNormal(v.normalOS);
    #if _CASTING_PUNCTUAL_LIGHT_SHADOW
        float3 lightDirectionWS = normalize(_LightPosition - positionWS);
    #else
        float3 lightDirectionWS = _LightDirection;
    #endif
    float4 positionCS = TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirectionWS));
    return ApplyShadowClamping(positionCS);
}

ThemeDepthVaryings ThemeDepthVert(ThemePassAttributes v)
{
    ThemeDepthVaryings o;
    float3 positionWS = ThemeSway(TransformObjectToWorld(v.positionOS.xyz), v.color);
    o.positionCS = TransformWorldToHClip(positionWS);
    o.normalWS = TransformObjectToWorldNormal(v.normalOS);
    o.positionWS = positionWS;
    o.smoothPart = v.color.a;
    return o;
}

half4 ThemeNullFrag() : SV_Target { return 0; }

void ThemeDepthNormalsFrag(ThemeDepthVaryings i, out half4 outNormalWS : SV_Target0
#ifdef _WRITE_RENDERING_LAYERS
    , out uint outRenderingLayers : SV_Target1
#endif
)
{
    // flat parts: facet normal, so the outline pass still finds every crease of the shared-vertex mesh
    half3 normalWS = ThemeNormalWS(i.positionWS, i.normalWS, i.smoothPart);
    #if defined(_GBUFFER_NORMALS_OCT)
        float3 n = normalize(normalWS);
        float2 oct = PackNormalOctQuadEncode(n);
        outNormalWS = half4(PackFloat2To888(saturate(oct * 0.5 + 0.5)), 0.0);
    #else
        outNormalWS = half4(NormalizeNormalPerPixel(normalWS), 0.0);
    #endif
    #ifdef _WRITE_RENDERING_LAYERS
        outRenderingLayers = EncodeMeshRenderingLayer();
    #endif
}

#endif
