Shader "BGMaster/Theme Unlit 2D"
{
    // Shared unlit for the BGMaster themes on the map's URP 2D Renderer: painted skies, horizon planes, glow cores.
    // _Pulse breathes the object's scale about its pivot and its brightness (a theme carries no scripts).
    Properties
    {
        [MainTexture] _BaseMap("Painting", 2D) = "white" {}
        [HDR] _BaseColor("Colour", Color) = (1,1,1,1)
        _Pulse("Pulse: scale amount, period (s), brightness amount", Vector) = (0,3,0,0)
        [ToggleUI] _LoopAfterEntrance("Pulse starts after the theme entrance", Float) = 0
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
            half4 _BaseColor;
            float4 _Pulse;
            half _LoopAfterEntrance;
        CBUFFER_END
        float _ThemeStageSettledTime;   // ThemeStage: when the entrance settled (Time.timeSinceLevelLoad), 1e9 while it runs
        struct A { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
        struct V { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; half glow : TEXCOORD1; };
        V Vert(A v)
        {
            V o;
            float3 origin = float3(UNITY_MATRIX_M._m03, UNITY_MATRIX_M._m13, UNITY_MATRIX_M._m23);
            float phase = frac(dot(origin, float3(0.131, 0.071, 0.317))) * 6.2831853;
            float s = sin(_Time.y * 6.2831853 / max(_Pulse.y, 0.1) + phase);
            s *= _LoopAfterEntrance > 0.5 ? saturate(_Time.y - _ThemeStageSettledTime) : 1.0;
            float3 world = TransformObjectToWorld(v.positionOS.xyz);
            world = origin + (world - origin) * (1 + _Pulse.x * s);
            o.positionCS = TransformWorldToHClip(world);
            o.uv = TRANSFORM_TEX(v.uv, _BaseMap);
            o.glow = 1 + _Pulse.z * s;
            return o;
        }
        half4 Frag(V i) : SV_Target
        {
            return half4(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb * _BaseColor.rgb * i.glow, 1);
        }
        ENDHLSL
        Pass
        {
            Name "ThemeUnlit2D"
            Tags { "LightMode"="Universal2D" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            ENDHLSL
        }
        Pass
        {
            Name "ThemeUnlitForward"
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            ENDHLSL
        }
    }
}
