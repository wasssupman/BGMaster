Shader "BGMaster/Festival Cel"
{
    // Harbor Cel, re-lit for dusk: the main light gives the three painted bands (its intensity scales the
    // half-light and lit bands above the shadow tint; 1 = the tints as painted) and every
    // point light (lanterns, lit windows) adds its own stepped pool of warm colour.
    // Vertex colour "Sway" (see FestivalSway.hlsl) makes lanterns, flags and leaves move in the wind;
    // its alpha marks flat parts, whose shared vertices get their facet normal here (FestivalSurface.hlsl).
    Properties
    {
        [MainTexture] _BaseMap("Painted surfaces", 2D) = "white" {}
        _Shade("Shadow tint", Color) = (0.34,0.29,0.56,1)
        _Mid("Half-light tint", Color) = (0.64,0.60,0.86,1)
        _Sun("Lit tint", Color) = (1.0,0.96,0.92,1)
        _LanternGain("Lantern pool strength", Range(0,3)) = 1.05
        _Saturation("Painted saturation", Range(0.8,1.6)) = 1.15
        _Rim("Rim glint", Color) = (0.11,0.08,0.05,1)
        _SwayAmount("Lantern sway (m)", Range(0,0.4)) = 0.10
        _FlutterAmount("Flag flutter (m)", Range(0,0.3)) = 0.06
        [Toggle] _PaletteCells("Palette cells (FestivalColors: uv = swatch cell, painted by projection)", Float) = 0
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
            half4 _Shade, _Mid, _Sun, _Rim;
            half _LanternGain, _Saturation;
            float _SwayAmount, _FlutterAmount;
            half _PaletteCells;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "CelForward"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "FestivalSway.hlsl"
            #include "FestivalSurface.hlsl"
            struct Attributes { float4 positionOS: POSITION; float3 normalOS: NORMAL; float2 uv: TEXCOORD0; half4 color: COLOR; };
            struct Varyings { float4 positionCS: SV_POSITION; float3 positionWS: TEXCOORD0; half3 normalWS: TEXCOORD1; float2 uv: TEXCOORD2;
                              float3 positionOS: TEXCOORD3; half smoothPart: TEXCOORD4; };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                o.positionWS = FestivalSway(TransformObjectToWorld(v.positionOS.xyz), v.color);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.positionOS = v.positionOS.xyz;   // unswayed: the painted texture rides with the part
                o.smoothPart = v.color.a;
                return o;
            }
            half4 Frag(Varyings i): SV_Target
            {
                #if defined(_MAIN_LIGHT_SHADOWS_SCREEN)
                    float4 shadowCoord = ComputeScreenPos(TransformWorldToHClip(i.positionWS));
                #else
                    float4 shadowCoord = TransformWorldToShadowCoord(i.positionWS);
                #endif
                Light key = GetMainLight(shadowCoord);
                half3 normal = FestivalNormalWS(i.positionWS, i.normalWS, i.smoothPart);
                half lit = saturate(dot(normal,key.direction)) * key.shadowAttenuation;
                half3 albedo;
                [branch] if (_PaletteCells > 0.5h)   // material constant: uniform branch, derivatives stay valid
                    albedo = FestivalPalette(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), i.uv, i.positionOS);
                else
                    albedo = SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
                half luma = dot(albedo,half3(.213,.715,.072));
                albedo = max(0,lerp(luma.xxx,albedo,_Saturation));
                // key.color = light colour x intensity. Its largest channel is the key level (1 for a light of
                // intensity 1 whose colour peaks at 1); the rest is the hue the lit band takes on.
                // The level scales how far the half-light and lit bands rise above the shadow tint:
                // 1 = the painted tints as authored, 0 = everything in shadow, above 1 = brighter (bloom may catch it).
                // Band thresholds stay on N.L x shadow, so the cel shapes do not move with intensity.
                half keyLevel = max(max(key.color.r,key.color.g),max(key.color.b,1e-3h));
                half3 keyTint = key.color / keyLevel;
                half3 shade = albedo*_Shade.rgb + half3(.010,.008,.030);
                half3 color = lerp(shade,albedo*_Mid.rgb,smoothstep(.15,.17,lit));
                color = lerp(color,albedo*_Sun.rgb*keyTint,smoothstep(.52,.545,lit));
                color = shade + (color - shade) * keyLevel;
                half3 eye = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half edge = 1-saturate(dot(eye,normal));
                color += smoothstep(.85,.91,edge)*smoothstep(.18,.53,lit)*_Rim.rgb*keyLevel;

                // Lantern pools: wrapped diffuse so floors and walls both catch them, three hard steps.
                half3 pools = 0;
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0;
                inputData.positionWS = i.positionWS;
                inputData.normalWS = normal;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                uint pixelLightCount = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light l = GetAdditionalLight(lightIndex, i.positionWS);
                    half ndl = saturate(dot(normal,l.direction)*.6h+.4h);
                    half e = ndl * l.distanceAttenuation;
                    half band = smoothstep(.060,.075,e)*.30h + smoothstep(.20,.23,e)*.30h + smoothstep(.60,.66,e)*.25h;
                    pools += l.color * band;
                LIGHT_LOOP_END
                #endif
                color += albedo * pools * _LanternGain;
                return half4(color,1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0
            HLSLPROGRAM
            #pragma vertex FestivalShadowVert
            #pragma fragment FestivalNullFrag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "FestivalPasses.hlsl"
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
