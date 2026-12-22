Shader "DetectiveCity/ShopLettering"
{
    Properties { [MainTexture] _MainTex("Font", 2D) = "white" {} }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex);
            SAMPLER(sampler_MainTex);
            struct Varyings { float4 position : SV_POSITION; float2 uv : TEXCOORD0; };
            Varyings Vert(float4 vertex : POSITION, float2 uv : TEXCOORD0)
            {
                Varyings o;
                o.position = TransformObjectToHClip(vertex.xyz);
                o.uv = uv;
                return o;
            }
            half4 Frag(Varyings i) : SV_Target
            {
                half coverage = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).a;
                return half4(.91h, .68h, .34h, coverage);
            }
            ENDHLSL
        }
    }
}
