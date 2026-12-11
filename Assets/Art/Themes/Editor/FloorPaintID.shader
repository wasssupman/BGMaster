// FloorPaintKit's ID pass (theme-production/references/painted-look.md): drawn with CommandBuffer.DrawRenderer into a
// float target, never by a camera. Per pixel: the floor's FloorPaintUV (the mesh's second UV set, TEXCOORD1) in red
// and green, and what the pixel is in blue (_Mark: 1 floor, .5 the hero object that moves in, 0 anything else).
// Editor only (this folder is not in player builds).
Shader "Hidden/BGMaster/FloorPaintID"
{
    Properties
    {
        _Mark("Mark", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        Pass
        {
            ZWrite On
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            float4x4 _FloorPaintVP;     // set by FloorPaintKit: the capture camera's GPU projection x view
            float _Mark;

            struct Attributes { float4 positionOS : POSITION; float2 uv1 : TEXCOORD1; };
            struct Varyings { float4 positionCS : SV_POSITION; float2 uv1 : TEXCOORD0; };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.positionCS = mul(_FloorPaintVP, float4(TransformObjectToWorld(v.positionOS.xyz), 1.0));
                o.uv1 = v.uv1;
                return o;
            }

            float4 frag(Varyings i) : SV_Target
            {
                return _Mark > 0.75 ? float4(i.uv1, 1.0, 1.0) : float4(0.0, 0.0, _Mark, 1.0);
            }
            ENDHLSL
        }
    }
}
