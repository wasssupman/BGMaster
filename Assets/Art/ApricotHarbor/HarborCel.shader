Shader "BGMaster/Harbor Cel"
{
    Properties
    {
        [MainTexture] _BaseMap("Painted surfaces", 2D) = "white" {}
        _Shade("Shadow tint", Color) = (0.46,0.52,0.76,1)
        _Mid("Half-light tint", Color) = (0.79,0.84,0.98,1)
        _Sun("Sunlit tint", Color) = (1,0.97,0.86,1)
        [Toggle] _Water("Canal glints", Float) = 0
        // Shared-vertex meshes (harbor_optimize.py): facets from derivatives, swatches by projection (HarborSurface.hlsl)
        [Toggle] _PaletteCells("Shared-vertex palette cells", Float) = 0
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
            half4 _Shade, _Mid, _Sun;
            half _Water, _PaletteCells;
        CBUFFER_END
        #include "HarborSurface.hlsl"

        // Facet normal for shared-vertex meshes, interpolated normal otherwise (derivatives taken unconditionally).
        half3 HarborNormalWS(float3 positionWS, half3 normalWS)
        {
            float3 facet = HarborFacetNormalWS(positionWS);
            return _PaletteCells > 0.5h ? (half3)facet : normalize(normalWS);
        }
        ENDHLSL

        Pass
        {
            Name "CelForward"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct Attributes { float4 positionOS: POSITION; float3 normalOS: NORMAL; float2 uv: TEXCOORD0; };
            struct Varyings { float4 positionCS: SV_POSITION; float3 positionWS: TEXCOORD0; half3 normalWS: TEXCOORD1; float2 uv: TEXCOORD2; float3 positionOS: TEXCOORD3; };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
                o.positionOS = v.positionOS.xyz;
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
                half3 normal = HarborNormalWS(i.positionWS, i.normalWS);
                half lit = saturate(dot(normal,key.direction)) * key.shadowAttenuation;
                half3 albedo;
                [branch] if (_PaletteCells > 0.5h)   // material constant: uniform branch, derivatives stay valid
                    albedo = HarborPalette(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), i.uv, i.positionOS);
                else
                    albedo = SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
                half luma = dot(albedo,half3(.213,.715,.072));
                albedo = max(0,lerp(luma.xxx,albedo,1.15h));
                half3 shade = albedo*_Shade.rgb + half3(.012,.014,.034);
                half3 light = albedo*_Sun.rgb;
                half3 color = lerp(shade,albedo*_Mid.rgb,smoothstep(.16,.18,lit));
                color = lerp(color,light,smoothstep(.54,.565,lit));
                half3 eye = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half edge = 1-saturate(dot(eye,normal));
                // Reserve the crisp sun glint for corners turned toward the key light.
                half rim = smoothstep(.85,.91,edge)*smoothstep(.18,.53,lit);
                color += rim*half3(.105,.083,.048);
                // The upper panes of the shop and carriage windows occupy this atlas swatch.
                if (i.uv.x >= .25 && i.uv.x < .375 && i.uv.y >= .75)
                {
                    float horizontal = abs(normal.x)>abs(normal.z) ? i.positionWS.z : i.positionWS.x;
                    float stripe = frac(horizontal*.50 + i.positionWS.y*.35);
                    half glass = .16 + .25*smoothstep(.62,.64,stripe)*(1-smoothstep(.85,.87,stripe));
                    color = lerp(color,half3(.25,.56,.69),glass);
                }
                if (_Water > .5h && normal.y > .8h)
                {
                    float2 p = i.positionWS.xz;
                    p += float2(_Time.y * .17, .045 * sin(_Time.y * .83 + p.x * .52));
                    float band = sin(p.y*12.7 + 1.25*sin(p.x*1.13));
                    float islands = sin(p.x*3.83 + sin(p.y*2.7)) + .39*sin(p.x*7.57-p.y);
                    half streak = smoothstep(.93,.985,band)*smoothstep(.56,.86,islands);
                    color = lerp(color,half3(.57,.90,.85),streak*.72);
                }
                return half4(color,1);
            }
            ENDHLSL
        }

        // Own DepthNormals so the ink pass (HarborInk) still sees every facet crease of shared-vertex meshes.
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode"="DepthNormals" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex DepthNormalsVert
            #pragma fragment DepthNormalsFrag
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            struct Attributes { float4 positionOS: POSITION; float3 normalOS: NORMAL; };
            struct Varyings { float4 positionCS: SV_POSITION; float3 positionWS: TEXCOORD0; half3 normalWS: TEXCOORD1; };
            Varyings DepthNormalsVert(Attributes v)
            {
                Varyings o;
                o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
                o.positionCS = TransformWorldToHClip(o.positionWS);
                o.normalWS = TransformObjectToWorldNormal(v.normalOS);
                return o;
            }
            void DepthNormalsFrag(Varyings i, out half4 outNormalWS : SV_Target0
            #ifdef _WRITE_RENDERING_LAYERS
                , out uint outRenderingLayers : SV_Target1
            #endif
            )
            {
                half3 normalWS = HarborNormalWS(i.positionWS, i.normalWS);
                #if defined(_GBUFFER_NORMALS_OCT)
                    float2 oct = PackNormalOctQuadEncode(normalize(normalWS));
                    outNormalWS = half4(PackFloat2To888(saturate(oct * 0.5 + 0.5)), 0.0);
                #else
                    outNormalWS = half4(NormalizeNormalPerPixel(normalWS), 0.0);
                #endif
                #ifdef _WRITE_RENDERING_LAYERS
                    outRenderingLayers = EncodeMeshRenderingLayer();
                #endif
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
    }
}
