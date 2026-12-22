Shader "DetectiveCity/HarbourMasonry"
{
    Properties
    {
        [MainTexture] _BaseMap("Colour", 2D) = "white" {}
        [MainColor] _BaseColor("Stone wash", Color) = (1,1,1,1)
        [Normal] _BumpMap("Normal", 2D) = "bump" {}
        _BumpScale("Relief", Float) = 1
        _OcclusionMap("Occlusion roughness metal", 2D) = "white" {}
        _Metres("Tile width", Float) = 2
        _Street("Road surface", Float) = 0
        _Smoothness("Polish", Float) = 0.42
        _Cull("Cull", Float) = 2
        _Cutoff("Alpha cutoff", Float) = 0.5
        _EmissionColor("Emission", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex LitPassVertex
            #pragma fragment LitPassFragment
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fog
            #define _NORMALMAP
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitInput.hlsl"
            float _Metres;
            half _Street;

            void Masonry(float3 p, float3 n, float4 tangent, out SurfaceData stone)
            {
                // A single scale across adjacent pieces keeps masonry courses continuous.
                float3 a = abs(n);
                bool top = a.y > max(a.x,a.z);
                float3 u = top ? float3(1,0,0) : (a.x > a.z ? float3(0,0,1) : float3(1,0,0));
                float3 v = top ? float3(0,0,1) : float3(0,1,0);
                float2 uv = float2(dot(p,u), dot(p,v)) / _Metres;
                InitializeStandardLitSurfaceData(uv, stone);
                half3 arm = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv).rgb;
                half stain = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv*.217 + .37).g;
                half amount = saturate((1.0h - arm.r) * 1.2h);
                half edge = top ? min(abs(p.x-3.92),abs(p.x+17)) : max(0,p.y);
                half damp = (1.0h - smoothstep(0, .68h, edge)) * saturate(.38h + stain);
                half rut = _Street * (1.0h - smoothstep(.16, .61, abs(abs(p.x+7.5)-1.09)));
                half sheen = saturate(.95h - arm.g + (stain-.57h)*.44h);
                stone.albedo *= (1.12h - .27h*stain) * (1-.32h*amount) * (1-.29h*damp-.085h*rut);
                stone.occlusion = 1-.77h*amount;
                stone.smoothness = saturate(.085h + _Smoothness * sheen + .11h*damp + .07h*rut);
                stone.metallic = 0;
                float3 detail = u*stone.normalTS.x + v*stone.normalTS.y;
                float3 bitangent = cross(n,tangent.xyz)*tangent.w;
                stone.normalTS = normalize(half3(dot(detail,tangent.xyz), dot(detail,bitangent),stone.normalTS.z));
            }
            #define InitializeStandardLitSurfaceData(uv, dst) Masonry(input.positionWS, input.normalWS, input.tangentWS, dst)
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitForwardPass.hlsl"
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
