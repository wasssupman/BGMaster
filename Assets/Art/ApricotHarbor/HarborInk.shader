Shader "BGMaster/Harbor Ink"
{
    Properties
    {
        _Ink ("Pigment", Color) = (0.10,0.13,0.23,1)
        _Width ("Silhouette width at 1080p", Range(0.5,5)) = 2.65
        _Crease ("Interior line strength", Range(0,1)) = 0.57
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off ZWrite Off ZTest Always
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareNormalsTexture.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Ink;
                float _Width, _Crease;
            CBUFFER_END
            struct Varyings { float4 positionCS : SV_POSITION; };
            Varyings Vert(uint id : SV_VertexID)
            {
                Varyings o; o.positionCS = GetFullScreenTriangleVertexPosition(id); return o;
            }
            float EyeDepth(float2 uv)
            {
                float d = SampleSceneDepth(uv);
                return unity_OrthoParams.w > 0.5 ? LinearDepthToEyeDepth(d) : LinearEyeDepth(d,_ZBufferParams);
            }
            half4 Frag(Varyings i):SV_Target
            {
                float2 uv = GetNormalizedScreenSpaceUV(i.positionCS);
                float z = EyeDepth(uv);
                // The distant cylindrical sky plate already has its own painted contours.
                if (z > 68) return 0;
                half3 n = SampleSceneNormals(uv);
                float2 pixel = rcp(_ScaledScreenParams.xy);
                float width = max(1.0,_Width*_ScaledScreenParams.y/1080.0);
                float gap=0, fold=0;
                const float2 axes[4]={float2(-1,0),float2(1,0),float2(0,-1),float2(0,1)};
                [unroll] for(int k=0;k<4;k++)
                {
                    float2 stepUV = axes[k]*pixel;
                    gap=max(gap,EyeDepth(uv+stepUV*width)-z);
                    fold=max(fold,1-dot(n,SampleSceneNormals(uv+stepUV*max(.8,width*.46))));
                }
                float slope=min(.40, max(abs(ddx(z)),abs(ddy(z))));
                float separation=smoothstep(.035*z+.025+slope,.075*z+.04+slope,gap);
                float crease=smoothstep(.27,.90,fold)*_Crease;
                return half4(_Ink.rgb,max(separation*.88,crease)*_Ink.a);
            }
            ENDHLSL
        }
    }
}
