Shader "DetectiveCity/FootContact"
{
    Properties { _BaseColor("Tint",Color) = (0.07,0.04,0.02,0.4) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
            CBUFFER_END
            struct Varying { float4 position : SV_POSITION; float2 uv : TEXCOORD0; };
            Varying Vert(float4 vertex : POSITION, float2 uv : TEXCOORD0)
            {
                Varying o;
                o.position = TransformObjectToHClip(vertex.xyz);
                o.uv = 2 * uv - 1;
                return o;
            }
            half4 Frag(Varying i) : SV_Target
            {
                half falloff = saturate(1 - dot(i.uv, i.uv));
                return half4(_BaseColor.rgb, _BaseColor.a * falloff * falloff);
            }
            ENDHLSL
        }
    }
}
