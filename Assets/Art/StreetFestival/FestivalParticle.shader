Shader "BGMaster/Festival Particle"
{
    // Premultiplied particles: confetti (hard paper squares, Dst = OneMinusSrcAlpha) and
    // lantern motes (soft discs, Dst = One, HDR boost for Bloom). Colour comes from the particle system.
    Properties
    {
        _Soft("Soft disc (0 = paper square)", Range(0,1)) = 0
        _Boost("HDR boost", Range(0,8)) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend("Destination blend", Float) = 10
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Name "FestivalParticle"
            Tags { "LightMode"="UniversalForward" }
            Blend One [_DstBlend]
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half _Soft, _Boost, _DstBlend;
            CBUFFER_END
            struct Attributes { float4 positionOS: POSITION; half4 color: COLOR; float2 uv: TEXCOORD0; };
            struct Varyings { float4 positionCS: SV_POSITION; half4 color: COLOR; float2 uv: TEXCOORD0; };
            Varyings Vert(Attributes v)
            {
                Varyings o;
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.color = v.color;
                o.uv = v.uv;
                return o;
            }
            half4 Frag(Varyings i): SV_Target
            {
                float2 p = i.uv * 2 - 1;
                half disc = saturate(1 - dot(p, p));
                half a = lerp(1.0h, disc * disc, _Soft) * i.color.a;
                return half4(i.color.rgb * _Boost * a, a);
            }
            ENDHLSL
        }
    }
}
