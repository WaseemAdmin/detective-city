Shader "DetectiveCity/BellComplexion"
{
    Properties
    {
        [MainTexture] _BaseMap("Complexion", 2D) = "white" {}
        [MainColor] _BaseColor("Tone", Color) = (0.94,0.94,0.98,1)
        [Normal] _BumpMap("Pores", 2D) = "bump" {}
        _BumpScale("Relief", Float) = 1
        _Smoothness("Polish", Float) = 0.29
        _Blink("Lid closure", Range(0,1)) = 0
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
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #define _NORMALMAP
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitInput.hlsl"
            float _Blink;

            void Portrait(float2 uv, float3 world, out SurfaceData skin)
            {
                InitializeStandardLitSurfaceData(uv, skin);
                // Millimetres in the fitted head. The masks follow the head through every turn.
                float3 p = TransformWorldToObject(world) * 1000;
                float x = abs(p.x);
                half front = smoothstep(40,62,p.z);
                half brim = smoothstep(-12,68,p.y);
                half socket = 1-smoothstep(.4,1.1,length((float2(x,p.y)-float2(30,30))/float2(25,17)));
                skin.albedo *= lerp(half3(.91,.84,.82),half3(.53,.51,.54),brim);
                skin.albedo *= 1-.16*socket*front;

                // Close cropped chin, upper lip and sideburn shadow. Fade the grain at distance.
                half jaw = 1-smoothstep(-63,-29,p.y-x*.61);
                half lip = 1-smoothstep(.55,1,length(float2(x/29,(p.y+24)/11)));
                half mouth = 1-smoothstep(.56,1,length(float2(x/30,(p.y+35)/10)));
                half side = smoothstep(48,66,x)*(1-smoothstep(17,40,p.y));
                half beard = saturate(max(jaw,max(side,lip)) - mouth)*smoothstep(0,30,p.z);
                float2 cell = float2(p.x+.21*p.y,p.y+.25*p.z);
                float aa = 1-smoothstep(.5,1.65,length(fwidth(cell)));
                float2 seed = floor(cell*float2(1.65,.94));
                float grain = frac(52.982*frac(dot(seed,float2(.06711,.005837))));
                skin.albedo *= lerp(half3(1,1,1),half3(.61,.67,.69)+aa*(grain-.5)*.49,beard);
                skin.smoothness *= 1-.32*beard;

                // The iris is in the scan. Mask the tear film and sweep a shaded lid over it.
                float2 d = float2(x-29.5,p.y-30);
                float edge = d.y + .022*d.x*d.x;
                float lid = lerp(6,-5.6,_Blink);
                half cover = front * saturate(1.7*_Blink) * (1-smoothstep(12,16,abs(d.x)))
                    * (1-smoothstep(5,8,abs(d.y))) * smoothstep(lid-1,lid+.5,edge);
                half rim = 1-smoothstep(.25,1.18,abs(edge-lid));
                half eye = front*(1-smoothstep(.8,1.12,length(d/float2(11,4))))*(1-cover);
                skin.albedo *= 1-.15*mouth;
                skin.albedo = lerp(skin.albedo, half3(.235,.139,.105)*(1-.86*rim), cover);
                skin.normalTS = normalize(lerp(skin.normalTS, half3(0,0,1), saturate(eye+cover)*.92));
                skin.smoothness = lerp(skin.smoothness,.67,eye);
            }
            #define InitializeStandardLitSurfaceData(uv, dst) Portrait(uv, input.positionWS, dst)
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitForwardPass.hlsl"
            ENDHLSL
        }
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }
}
