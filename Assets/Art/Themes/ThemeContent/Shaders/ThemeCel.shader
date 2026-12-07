Shader "BGMaster/Theme Cel"
{
    // One cel shader for every battle-backdrop theme (replaces Harbor Cel and Festival Cel).
    // The main light gives the three painted bands (its intensity scales the half-light and lit bands above
    // the shadow tint; 1 = the tints as painted); every point light adds a stepped pool of its colour.
    // Vertex colour "Sway" (ThemeSway.hlsl) moves lanterns, flags and leaves; its alpha marks smooth parts.
    // Shared constants live in ThemeStyle.hlsl and are not properties. A theme customises through the properties
    // below, which the shared builder sets from its Theme object (ThemeSceneBuilder.CreateMaterials).
    //
    // With the default properties this computes what Festival Cel computed. Harbor Cel is reached with
    // _KeyResponse 0, _Bands (.16,.18,.54,.565), its own _ShadeFloor / _Rim, _LanternGain 0, no sway, mirror palette
    // tiles, glass stripes and canal glints (FestivalEditorBridge.HarborThemeCelValues).
    // Colour properties are sRGB in the material; the old shaders' constants were linear.
    // _ShadowStep and _PoolMerge are lighting options, off by default (= the look as it was).
    // It is also the shader of the game's map themes (ThemeContent, the platform the game copies; user 2026-12-07: no
    // 2D-renderer workarounds). The theme prefab brings its sun (a Directional Light) and post (a Volume); for the map
    // it adds a floating bob (_Bob, _LoopAfterEntrance) and an inverted-hull outline (_InkWidth, _InkColor), both off
    // by default, so the BGMaster scenes draw as before.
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
        _KeyResponse("Key light response (0 = ignore its colour and intensity)", Range(0,1)) = 1
        _Bands("Band thresholds: half-light from, to; lit from, to", Vector) = (0.15,0.17,0.52,0.545)
        [ToggleUI] _ShadowStep("Cut cast shadows before the bands (no half-shadow halo)", Float) = 0
        [ToggleUI] _PoolMerge("Sum point lights, then apply the falloff once", Float) = 0
        _Wind("Wind direction (x, z)", Vector) = (0.94,0.34,0,0)
        _SwayAmount("Lantern sway (m)", Range(0,0.4)) = 0.10
        _FlutterAmount("Flag flutter (m)", Range(0,0.3)) = 0.06
        [ToggleUI] _PaletteCells("Palette cells (uv = swatch cell, painted by projection)", Float) = 0
        [Enum(VertexAlpha,0,Facets,1,Smooth,2)] _FacetMode("Face normals", Float) = 0
        _PaletteTile("Palette tile: metres, phase margin, paint margin, mirror", Vector) = (2.2,0.0546875,0.0546875,0)
        _PaletteGrid("Palette cells: across, down", Vector) = (8,4,0,0)
        [Toggle(_WATER_GLINT)] _Water("Canal glints on upward faces", Float) = 0
        [Toggle(_GLASS_STRIPES)] _Glass("Glass stripes inside the uv rect", Float) = 0
        _GlassRect("Glass uv rect: xMin, xMax, yMin, yMax", Vector) = (0.25,0.375,0.75,1)
        _GlassColor("Glass colour", Color) = (0.537,0.774,0.849,1)
        _WaterColor("Canal glint colour", Color) = (0.780,0.955,0.931,1)
        _Bob("Floating bob: metres, period (s)", Vector) = (0,6,0,0)
        [ToggleUI] _LoopAfterEntrance("Bob starts after the theme entrance", Float) = 0
        _InkColor("Outline colour (inverted hull)", Color) = (0.12,0.10,0.22,1)
        _InkWidth("Outline width (px at 1080 lines, 0 = none)", Range(0,6)) = 0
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
            half4 _Shade, _Mid, _Sun, _ShadeFloor, _Rim, _GlassColor, _WaterColor, _InkColor;
            float4 _PaletteTile, _PaletteGrid, _GlassRect, _Bands, _Wind, _Bob;
            half _LanternGain, _Saturation, _KeyResponse, _ShadowStep, _PoolMerge, _LoopAfterEntrance;
            float _SwayAmount, _FlutterAmount, _InkWidth;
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
                o.positionWS = ThemeMove(TransformObjectToWorld(v.positionOS.xyz), v.color);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.positionOS = v.positionOS.xyz;   // unmoved: the painted texture rides with the part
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
                // Default: the bands are cut from N.L x shadow, so a soft shadow edge passes through the half-light band
                // (a halo). _ShadowStep: bands from N.L alone, and the cast shadow is cut once on its own.
                half shadow = 1;
                half lit = saturate(dot(normal,key.direction));
                [branch] if (_ShadowStep > 0.5h)
                    shadow = smoothstep(THEME_SHADOW_CUT.x,THEME_SHADOW_CUT.y,key.shadowAttenuation);
                else
                    lit *= key.shadowAttenuation;
                half3 albedo;
                [branch] if (_PaletteCells > 0.5h)   // material constant: uniform branch, derivatives stay valid
                    albedo = ThemePalette(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), i.uv, i.positionOS);
                else
                    albedo = SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
                half luma = dot(albedo,THEME_LUMA);
                albedo = max(0,lerp(luma.xxx,albedo,_Saturation));
                // key.color = light colour x intensity. Its largest channel is the key level (1 for a light of
                // intensity 1 whose colour peaks at 1); the rest is the hue the lit band takes on.
                // The level scales how far the half-light and lit bands rise above the shadow tint:
                // 1 = the painted tints as authored, 0 = everything in shadow, above 1 = brighter (bloom may catch it).
                // Band thresholds stay on N.L x shadow, so the cel shapes do not move with intensity.
                // _KeyResponse 0 ignores the light (the level is 1 and the hue white), as Harbor Cel did.
                half keyLevel = max(max(key.color.r,key.color.g),max(key.color.b,1e-3h));
                half3 keyTint = key.color / keyLevel;
                [branch] if (_KeyResponse < 0.999h)
                {
                    keyLevel = lerp(1.0h,keyLevel,_KeyResponse);
                    keyTint = lerp(half3(1,1,1),keyTint,_KeyResponse);
                }
                half3 shade = albedo*_Shade.rgb + _ShadeFloor.rgb;
                half3 color = lerp(shade,albedo*_Mid.rgb,smoothstep(_Bands.x,_Bands.y,lit));
                color = lerp(color,albedo*_Sun.rgb*keyTint,smoothstep(_Bands.z,_Bands.w,lit));
                color = shade + (color - shade) * keyLevel;
                [branch] if (_ShadowStep > 0.5h) { color = lerp(shade,color,shadow); lit *= shadow; }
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
                    color = lerp(color,_GlassColor.rgb,glass);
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
                    color = lerp(color,_WaterColor.rgb,streak*.72);
                }
                #endif

                // Point-light pools: wrapped diffuse so floors and walls both catch them, smooth falloff (ThemeStyle.hlsl).
                // Default: each light gets its falloff, then they are added. _PoolMerge: the lights' strengths
                // are summed and the falloff is applied once; the pool takes the strength-weighted colour of the lights. One light alone
                // gives the same pool either way.
                half3 pools = 0;
                #if defined(_ADDITIONAL_LIGHTS)
                half3 energy = 0;
                half level = 0;
                InputData inputData = (InputData)0;
                inputData.positionWS = i.positionWS;
                inputData.normalWS = normal;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                uint pixelLightCount = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(pixelLightCount)
                    Light l = GetAdditionalLight(lightIndex, i.positionWS);
                    half ndl = saturate(dot(normal,l.direction)*THEME_POOL_WRAP.x+THEME_POOL_WRAP.y);
                    half e = ndl * l.distanceAttenuation;
                    pools += l.color * ThemePoolFalloff(e);
                    energy += l.color * e;
                    level += e;
                LIGHT_LOOP_END
                [branch] if (_PoolMerge > 0.5h)
                    pools = energy / max(level,1e-4h) * ThemePoolFalloff(level);
                #endif
                color += albedo * pools * _LanternGain;
                return half4(color,1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ThemeInk"
            Tags { "LightMode"="SRPDefaultUnlit" }
            Cull Front
            HLSLPROGRAM
            #pragma vertex ThemeInkVert
            #pragma fragment ThemeInkFrag
            #include "ThemePasses.hlsl"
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
