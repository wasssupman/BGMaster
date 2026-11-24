Shader "BGMaster/Festival Glow"
{
    // Lit paper lanterns and warm windows: the palette colour pushed above 1 so Bloom picks it up,
    // hotter where the paper faces the camera. Lanterns (non-zero sway phase) sway and flicker
    // like candles; windows (phase 0) stay steady.
    Properties
    {
        [MainTexture] _BaseMap("Paper colours", 2D) = "white" {}
        _Glow("Glow", Range(0,8)) = 2.4
        _Core("Candle core", Color) = (1,0.86,0.62,1)
        _Flicker("Candle flicker", Range(0,0.5)) = 0.14
        _SwayAmount("Lantern sway (m)", Range(0,0.4)) = 0.10
        _FlutterAmount("Flag flutter (m)", Range(0,0.3)) = 0.06
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_BaseMap);
        SAMPLER(sampler_BaseMap);
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _Core;
            half _Glow, _Flicker;
            float _SwayAmount, _FlutterAmount;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "GlowForward"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "FestivalSway.hlsl"
            #include "FestivalSurface.hlsl"
            struct Attributes { float4 positionOS: POSITION; float3 normalOS: NORMAL; float2 uv: TEXCOORD0; half4 color: COLOR; };
            struct Varyings { float4 positionCS: SV_POSITION; float3 positionWS: TEXCOORD0; half3 normalWS: TEXCOORD1; float2 uv: TEXCOORD2; half phase: TEXCOORD3;
                              float3 positionOS: TEXCOORD4; half smoothPart: TEXCOORD5; };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                o.positionWS = FestivalSway(TransformObjectToWorld(v.positionOS.xyz), v.color);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.phase = v.color.g;
                o.positionOS = v.positionOS.xyz;
                o.smoothPart = v.color.a;
                return o;
            }
            half4 Frag(Varyings i): SV_Target
            {
                half3 paper = FestivalPalette(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), i.uv, i.positionOS);
                half3 normal = FestivalNormalWS(i.positionWS, i.normalWS, i.smoothPart);
                half facing = saturate(dot(normal, GetWorldSpaceNormalizeViewDir(i.positionWS)));
                half heat = lerp(.7h, 1.15h, smoothstep(.2h,.9h,facing));
                float t = _Time.y;
                half candle = 1.0h + step(0.002h, i.phase) * _Flicker *
                    (half)(0.6 * sin(t * 8.3 + i.phase * 40.0) + 0.4 * sin(t * 19.7 + i.phase * 23.0));
                half3 c = (paper * _Glow * heat + _Core.rgb * smoothstep(.75h,1.0h,facing) * .35h * _Glow) * candle;
                return half4(c,1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex FestivalDepthVert
            #pragma fragment FestivalNullFrag
            #include "FestivalPasses.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode"="DepthNormals" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex FestivalDepthVert
            #pragma fragment FestivalDepthNormalsFrag
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #include "FestivalPasses.hlsl"
            ENDHLSL
        }
    }
}
