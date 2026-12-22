Shader "DetectiveCity/HarbourPaint"
{
    Properties
    {
        [MainTexture] _BaseMap("Grain", 2D) = "white" {}
        [MainColor] _BaseColor("Finish", Color) = (1,1,1,1)
        _OcclusionMap("Wear",2D) = "white" {}
        _Smoothness("Polish",Range(0,1)) = .46
        _Metallic("Metal", Range(0,1)) = 0
        _Joinery("Wood", Float) = 0
        _Cull("Cull", Float) = 2
        _Cutoff("Cutoff", Float) = .5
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
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitInput.hlsl"
            half _Joinery;
            void FinishSurface(float3 p, float3 normal, out SurfaceData surface)
            {
                surface = (SurfaceData)0;
                float2 uv = float2(p.x + p.z*.91, p.y + p.x*.07);
                float2 grainUV = lerp(uv*.58,uv*float2(.77,.26),_Joinery);
                half3 wear = SAMPLE_TEXTURE2D(_OcclusionMap,sampler_OcclusionMap,grainUV).rgb;
                half grain = SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,grainUV.yx).r;
                half dirt = saturate(.62 - p.y + (wear.g-.5)*.45);
                half worn = saturate(.75*(1-wear.r) + max(0, .36-grain));
                half3 patina = half3(.41,.33,.23);
                half3 colour = _BaseColor.rgb * (1 + (grain-.37)*lerp(.14,.95,_Joinery));
                surface.albedo = lerp(colour,patina, saturate(dirt*.29 + worn*lerp(.055,.62,_Joinery)));
                surface.smoothness = saturate(_Smoothness + .11 - .17*wear.g - dirt*.32 - worn*.29);
                surface.metallic = _Metallic;
                surface.occlusion = 1-worn*.33;
                surface.alpha = 1;
                surface.normalTS = half3(0,0,1);
            }
            #define InitializeStandardLitSurfaceData(uv,dst) FinishSurface(input.positionWS,input.normalWS,dst)
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitForwardPass.hlsl"
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
