Shader "DetectiveCity/Investigator"
{
    Properties
    {
        [MainTexture] _BaseMap("Garment and skin", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1,1,1,1)
        [Normal] _BumpMap("Detail", 2D) = "bump" {}
        _BumpScale("Detail strength", Float) = 0.86
        _Metallic("Metallic", Float) = 0
        _Smoothness("Smoothness", Range(0,1)) = 0.26
        _Cull("Cull", Float) = 2
        _Cutoff("Cutoff", Float) = 0.5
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

            // Isolate the olive fabric on this specific character, keeping skin and denim intact.
            void InvestigatorSurface(float2 uv, out SurfaceData surface)
            {
                InitializeStandardLitSurfaceData(uv, surface);
                half3 c = surface.albedo;
                half jacket = smoothstep(0.012h, 0.055h, min(c.r, c.g) - c.b)
                    * (1.0h - smoothstep(0.036h, 0.095h, c.r - c.g));
                surface.albedo = lerp(c, c.g * half3(1.09h,.66h,.45h), jacket);
                half lightFabric = smoothstep(.62h,.8h,min(c.r, min(c.g,c.b)));
                surface.albedo *= lerp(half3(1,1,1),half3(.31h,.235h,.18h),lightFabric);
                half denim = smoothstep(.009h, .042h, c.b - c.r);
                surface.albedo = lerp(surface.albedo, c.g * half3(.57h, .51h, .46h), denim);
                surface.smoothness = lerp(.13h, .34h, jacket);
            }
            #define InitializeStandardLitSurfaceData InvestigatorSurface
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitForwardPass.hlsl"
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
