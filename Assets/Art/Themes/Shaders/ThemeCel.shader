Shader "BGMaster/Theme Cel"
{
    // One cel shader for every battle-backdrop theme (replaces Harbor Cel and Festival Cel).
    // The main light gives the three painted bands (its intensity scales the half-light and lit bands above
    // the shadow tint; 1 = the tints as painted); every point light adds a stepped pool of its colour.
    // Vertex colour "Sway" (ThemeSway.hlsl) moves lanterns, flags and leaves; its alpha marks smooth parts.
    // Band thresholds live in ThemeStyle.hlsl and are not properties: every theme shares them.
    //
    // Step A (2026-11-27): same output as Festival Cel with the default properties. Harbor's differences are
    // options: _FacetMode, _PaletteTile, _ShadeFloor, _Rim, canal glints, glass stripes.
    Properties
    {
        [MainTexture] _BaseMap("Painted surfaces", 2D) = "white" {}
        _Shade("Shadow tint", Color) = (0.34,0.29,0.56,1)
        _Mid("Half-light tint", Color) = (0.64,0.60,0.86,1)
        _Sun("Lit tint", Color) = (1.0,0.96,0.92,1)
        // colour properties are sRGB: this default is linear (0.010, 0.008, 0.030), Festival Cel's constant
        _ShadeFloor("Shadow floor (added to every shadow)", Color) = (0.09985,0.08610,0.18975,1)
        _LanternGain("Point-light pool strength", Range(0,3)) = 1.05
        _Saturation("Painted saturation", Range(0.8,1.6)) = 1.15
        _Rim("Rim glint", Color) = (0.11,0.08,0.05,1)
        _SwayAmount("Lantern sway (m)", Range(0,0.4)) = 0.10
        _FlutterAmount("Flag flutter (m)", Range(0,0.3)) = 0.06
        [Toggle] _PaletteCells("Palette cells (uv = swatch cell, painted by projection)", Float) = 0
        [Enum(VertexAlpha,0,Facets,1,Smooth,2)] _FacetMode("Face normals", Float) = 0
        _PaletteTile("Palette tile: metres, phase margin, paint margin, mirror", Vector) = (2.2,0.0546875,0.0546875,0)
        [Toggle(_WATER_GLINT)] _Water("Canal glints on upward faces", Float) = 0
        [Toggle(_GLASS_STRIPES)] _Glass("Glass stripes inside the uv rect", Float) = 0
        _GlassRect("Glass uv rect: xMin, xMax, yMin, yMax", Vector) = (0.25,0.375,0.75,1)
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
            half4 _Shade, _Mid, _Sun, _ShadeFloor, _Rim;
            float4 _PaletteTile, _GlassRect;
            half _LanternGain, _Saturation;
            float _SwayAmount, _FlutterAmount;
            half _PaletteCells, _FacetMode, _Water, _Glass;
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
            #pragma shader_feature_local_fragment _ _WATER_GLINT
            #pragma shader_feature_local_fragment _ _GLASS_STRIPES
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "ThemeStyle.hlsl"
            #include "ThemeSway.hlsl"
            #include "ThemeSurface.hlsl"
            struct Attributes { float4 positionOS: POSITION; float3 normalOS: NORMAL; float2 uv: TEXCOORD0; half4 color: COLOR; };
            struct Varyings { float4 positionCS: SV_POSITION; float3 positionWS: TEXCOORD0; half3 normalWS: TEXCOORD1; float2 uv: TEXCOORD2;
                              float3 positionOS: TEXCOORD3; half smoothPart: TEXCOORD4; };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                o.positionWS = ThemeSway(TransformObjectToWorld(v.positionOS.xyz), v.color);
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
                half3 normal = ThemeNormalWS(i.positionWS, i.normalWS, i.smoothPart);
                half lit = saturate(dot(normal,key.direction)) * key.shadowAttenuation;
                half3 albedo;
                [branch] if (_PaletteCells > 0.5h)   // material constant: uniform branch, derivatives stay valid
                    albedo = ThemePalette(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), i.uv, i.positionOS);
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
                half3 shade = albedo*_Shade.rgb + _ShadeFloor.rgb;
                half3 color = lerp(shade,albedo*_Mid.rgb,smoothstep(THEME_BAND_MID.x,THEME_BAND_MID.y,lit));
                color = lerp(color,albedo*_Sun.rgb*keyTint,smoothstep(THEME_BAND_LIT.x,THEME_BAND_LIT.y,lit));
                color = shade + (color - shade) * keyLevel;
                half3 eye = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half edge = 1-saturate(dot(eye,normal));
                // Reserve the crisp glint for corners turned toward the key light.
                color += smoothstep(THEME_RIM_EDGE.x,THEME_RIM_EDGE.y,edge)*smoothstep(THEME_RIM_LIT.x,THEME_RIM_LIT.y,lit)*_Rim.rgb*keyLevel;

                #if defined(_GLASS_STRIPES)
                if (i.uv.x >= _GlassRect.x && i.uv.x < _GlassRect.y && i.uv.y >= _GlassRect.z && i.uv.y < _GlassRect.w)
                {
                    float horizontal = abs(normal.x)>abs(normal.z) ? i.positionWS.z : i.positionWS.x;
                    float stripe = frac(horizontal*.50 + i.positionWS.y*.35);
                    half glass = .16 + .25*smoothstep(.62,.64,stripe)*(1-smoothstep(.85,.87,stripe));
                    color = lerp(color,half3(.25,.56,.69),glass);
                }
                #endif
                #if defined(_WATER_GLINT)
                if (normal.y > .8h)
                {
                    float2 p = i.positionWS.xz;
                    p += float2(_Time.y * .17, .045 * sin(_Time.y * .83 + p.x * .52));
                    float band = sin(p.y*12.7 + 1.25*sin(p.x*1.13));
                    float islands = sin(p.x*3.83 + sin(p.y*2.7)) + .39*sin(p.x*7.57-p.y);
                    half streak = smoothstep(.93,.985,band)*smoothstep(.56,.86,islands);
                    color = lerp(color,half3(.57,.90,.85),streak*.72);
                }
                #endif

                // Point-light pools: wrapped diffuse so floors and walls both catch them, three hard steps.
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
            #pragma vertex ThemeShadowVert
            #pragma fragment ThemeNullFrag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "ThemePasses.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex ThemeDepthVert
            #pragma fragment ThemeNullFrag
            #include "ThemePasses.hlsl"
            ENDHLSL
        }

        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode"="DepthNormals" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex ThemeDepthVert
            #pragma fragment ThemeDepthNormalsFrag
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #include "ThemePasses.hlsl"
            ENDHLSL
        }
    }
}
