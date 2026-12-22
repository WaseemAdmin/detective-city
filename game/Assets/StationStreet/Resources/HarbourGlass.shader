Shader "DetectiveCity/HarbourGlass"
{
    Properties
    {
        _Panorama("Harbour sky", 2D) = "gray" {}
        _Patina("Weather marks", 2D) = "white" {}
        _Opacity("Tint",Range(0,1)) = .46
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha
            Cull Back
            ZWrite Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_Panorama);
            SAMPLER(sampler_Panorama);
            TEXTURE2D(_Patina);
            SAMPLER(sampler_Patina);
            CBUFFER_START(UnityPerMaterial)
                half _Opacity;
            CBUFFER_END
            struct Varyings
            {
                float4 position : SV_POSITION;
                float3 world : TEXCOORD0;
                float3 normal : TEXCOORD1;
            };
            Varyings Vert(float4 vertex : POSITION, float3 normal : NORMAL)
            {
                Varyings o;
                o.world = TransformObjectToWorld(vertex.xyz);
                o.position = TransformWorldToHClip(o.world);
                o.normal = TransformObjectToWorldNormal(normal);
                return o;
            }
            half4 Frag(Varyings i) : SV_Target
            {
                float3 view = GetWorldSpaceNormalizeViewDir(i.world);
                float3 n = normalize(i.normal);
                float2 plane = float2(i.world.x + i.world.z, i.world.y);
                half marks = SAMPLE_TEXTURE2D(_Patina, sampler_Patina, plane*.76).g;
                float3 dir = reflect(-view,n);
                float2 uv = float2(.875 - atan2(dir.z,dir.x)*.159155, .5 + asin(clamp(dir.y,-1,1))*.31831);
                half3 sky = SAMPLE_TEXTURE2D_LOD(_Panorama,sampler_Panorama,uv,3.2).rgb;
                half edge = pow(1-saturate(dot(n,view)),3);
                half facade = smoothstep(.82h,.93h,_Opacity);
                half3 window = half3(.065,.095,.096) + min(sky,1.3)*(.32h+.38h*edge);
                window *= lerp(1.0h,.55h,facade);
                return half4(window * (.93h + .12h*marks), saturate(_Opacity+.44h*edge+.16h*(marks-.5h)));
            }
            ENDHLSL
        }
    }
}
