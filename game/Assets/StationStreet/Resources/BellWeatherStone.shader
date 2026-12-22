Shader "DetectiveCity/BellWeatherStone"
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
        HLSLINCLUDE
            #define _NORMALMAP
            #include "Packages/com.unity.render-pipelines.universal/Shaders/LitInput.hlsl"
            float _Metres;
            half _Street;

            // Low frequency drainage basins with a noisy edge cut by the scanned joints.
            float Basin(float2 p)
            {
                float2 cell = floor(p);
                float2 t = frac(p);
                t = t*t*(3-2*t);
                float4 a = dot(cell, float2(127.1,311.7)) + float4(0,127.1,311.7,438.8);
                float4 b = frac(sin(a) * 43758.5453);
                return lerp(lerp(b.x,b.y,t.x), lerp(b.z,b.w,t.x), t.y);
            }

            void StoneSurface(float3 p, float3 n, out SurfaceData stone, out float3 u, out float3 v, out half wet)
            {
                // A single scale across adjacent pieces keeps masonry courses continuous.
                float3 a = abs(n);
                bool top = a.y > max(a.x,a.z);
                u = top ? float3(1,0,0) : (a.x > a.z ? float3(0,0,1) : float3(1,0,0));
                v = top ? float3(0,0,1) : float3(0,1,0);
                float2 uv = float2(dot(p,u), dot(p,v)) / _Metres;
                InitializeStandardLitSurfaceData(uv, stone);
                half3 arm = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv).rgb;
                half stain = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv*.217 + .37).g;
                half amount = saturate((1.0h - arm.r) * 1.2h);
                float above = p.y - max(0.0,p.z-6)*.075;
                half edge = top ? abs(abs(p.x)-3.12) : max(0,above-.12);
                half damp = (1.0h - smoothstep(.02,.82,edge)) * saturate(.34h + stain);
                half soot = saturate((.57h - stain)*1.75h + .14h);
                half sheen = saturate(.92h - arm.g + (stain-.57h)*.44h);
                stone.albedo *= (1.06h - .27h*soot) * (1-.28h*amount) * (1-.36h*damp);
                stone.occlusion = (1-.8h*amount) * (1-.17h*damp);
                stone.smoothness = saturate(.085h + _Smoothness * sheen + .11h*damp);
                stone.metallic = 0;
                wet = 0;
                if (_Street > 0 && n.y > .85)
                {
                    half rut = 1 - smoothstep(.04,.39,abs(abs(p.x)-.92));
                    float pool = .69*Basin(p.xz*float2(1.17,.66)+2.33)
                        + .22*Basin(p.xz*3.21) + .16*arm.r - .08*arm.g;
                    wet = _Street * smoothstep(.555,.69,pool+.095*rut+.084*damp);
                    stone.albedo *= 1 - .38*wet - .07*rut;
                    stone.normalTS.xy *= 1 - .89*wet;
                    stone.smoothness = lerp(clamp(stone.smoothness,.31,.68),.963h,wet);
                }
            }
        ENDHLSL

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
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BOX_PROJECTION
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ LIGHTMAP_ON
            #pragma multi_compile _ DIRLIGHTMAP_COMBINED
            #pragma multi_compile _ LIGHTMAP_SHADOW_MIXING
            #pragma multi_compile _ SHADOWS_SHADOWMASK
            // Reflect nearby gas mantles even in synchronous stills without a refreshed probe.
            half3 Glint(float3 p, float3 ray, float3 lamp)
            {
                float3 d = lamp - p;
                float2 gap = (ray.xz * d.y / max(.06,ray.y) - d.xz) * float2(.84,.34);
                float strength = saturate(1.0 - dot(d,d)*.007);
                return half3(1,.47,.15) * strength * strength / (1 + 9*dot(gap,gap));
            }

            void Masonry(float3 p, float3 n, float4 tangent, out SurfaceData stone)
            {
                float3 u, v;
                half wet;
                StoneSurface(p, n, stone, u, v, wet);
                if (wet > 0)
                {
                    float3 view = SafeNormalize(GetWorldSpaceViewDir(p));
                    float3 water = normalize(n + float3(stone.normalTS.x,0,stone.normalTS.y)*.38);
                    float3 ray = reflect(-view,water);
                    half fresnel = pow(1 - saturate(dot(view,water)),4);
                    half3 sky = half3(.35,.42,.52) * smoothstep(.2,1,ray.y - abs(ray.x)*1.9 + .6);
                    half3 fire = Glint(p,ray,float3(-4.08,3.6,4.97))
                               + Glint(p,ray,float3(4,2.36,-.45)) + Glint(p,ray,float3(4,2.36,4.4))
                               + Glint(p,ray,float3(5,4.01,6));
                    stone.emission += wet * ((.06 + fresnel*.53)*sky + .83*fire);
                }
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
        Pass
        {
            Name "Meta"
            Tags { "LightMode"="Meta" }
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex StoneMetaVertex
            #pragma fragment StoneMetaFragment
            #pragma shader_feature EDITOR_VISUALIZATION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/UniversalMetaPass.hlsl"

            struct StoneMetaVaryings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                #ifdef EDITOR_VISUALIZATION
                    float2 vizUV : TEXCOORD2;
                    float4 lightCoord : TEXCOORD3;
                #endif
            };

            StoneMetaVaryings StoneMetaVertex(Attributes input)
            {
                StoneMetaVaryings o = (StoneMetaVaryings)0;
                // Lightmap UVs position the chart. The original surface drives the stone courses.
                o.positionWS = TransformObjectToWorld(input.positionOS.xyz);
                o.normalWS = TransformObjectToWorldNormal(input.normalOS);
                o.positionCS = UnityMetaVertexPosition(input.positionOS.xyz, input.uv1, input.uv2);
                #ifdef EDITOR_VISUALIZATION
                    UnityEditorVizData(input.positionOS.xyz, input.uv0, input.uv1, input.uv2, o.vizUV, o.lightCoord);
                #endif
                return o;
            }

            half4 StoneMetaFragment(StoneMetaVaryings i) : SV_Target
            {
                SurfaceData stone;
                float3 u, v;
                half wet;
                StoneSurface(i.positionWS, normalize(i.normalWS), stone, u, v, wet);
                MetaInput bounce = (MetaInput)0;
                bounce.Albedo = stone.albedo;
                // Sky and gaslight glints depend on the viewer and must never emit baked light.
                #ifdef EDITOR_VISUALIZATION
                    bounce.VizUV = i.vizUV;
                    bounce.LightCoord = i.lightCoord;
                #endif
                return UnityMetaFragment(bounce);
            }
            ENDHLSL
        }
    }
}
