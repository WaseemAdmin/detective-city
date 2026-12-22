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
        [HideInInspector] _Timber("Timber finish", Float) = 0
        _GrainTurn("Turn grain by a quarter turn", Float) = 0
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
            half _Timber;
            half _GrainTurn;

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

            void BellSurface(float3 p, float3 n, out SurfaceData stone, out float3 u, out float3 v, out half wet)
            {
                // A single scale across adjacent pieces keeps masonry courses continuous.
                float3 a = abs(n);
                bool top = a.y > max(a.x,a.z);
                u = top ? float3(1,0,0) : (a.x > a.z ? float3(0,0,1) : float3(1,0,0));
                v = top ? float3(0,0,1) : float3(0,1,0);
                if (_Timber > .5h && _GrainTurn > .5h)
                {
                    float3 original = u;
                    u = v;
                    v = -original;
                }
                float2 uv = float2(dot(p,u), dot(p,v)) / max(_Metres, .05);
                InitializeStandardLitSurfaceData(uv, stone);
                half3 arm = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv).rgb;
                half stain = SAMPLE_TEXTURE2D(_OcclusionMap, sampler_OcclusionMap, uv * float2(.29,.18) + .37).g;
                half cavity = saturate(1.0h - arm.r);
                float above = p.y - max(0.0,p.z-6)*.075;
                half lower = 1 - smoothstep(.05, 1.15, above);
                half soot = (1 - smoothstep(.31h, .61h, stain)) * (.31h + .46h * cavity);
                half damp = lower * saturate(.28h + stain * .64h);
                half rainTrace = smoothstep(.37h, .71h, stain) * smoothstep(.12h, .7h, cavity);
                half smoothness = 1.0h - arm.g;

                if (_Timber > .5h)
                {
                    // Lift dark fibres relative to the paint tint, keeping the scan's hue and joints.
                    half3 lifted = sqrt(max(0.0h, stone.albedo * _BaseColor.rgb));
                    stone.albedo = lerp(stone.albedo, lifted, .20h);
                    // Peeling paint leaves pale fibres on exposed edges; joints retain road grime.
                    half fibres = smoothstep(.54h, .84h, arm.g) * (1 - cavity);
                    half wear = fibres * (.16h + .24h * stain);
                    stone.albedo = lerp(stone.albedo, stone.albedo * half3(1.18h,1.13h,1.05h), wear);
                    stone.albedo *= 1 - .12h * soot - .14h * damp - .09h * rainTrace;
                    stone.smoothness = saturate(.04h + smoothness * _Smoothness + .10h * damp - .09h * fibres);
                }
                else
                {
                    stone.albedo *= (1.05h - .19h * soot - .13h * rainTrace) * (1 - .23h * damp);
                    stone.smoothness = saturate(.065h + smoothness * _Smoothness + .12h * damp);
                }
                stone.occlusion = lerp(.32h, 1.0h, arm.r) * (1 - .12h * damp);
                // Stone and timber remain dielectric even when a finish uses the default ARM texture.
                stone.metallic = min(arm.b, .06h);
                wet = 0;
                if (_Street > 0 && n.y > .85)
                {
                    // Accentuate wheel tracks on the original straight section.
                    half rut = (1 - smoothstep(.04,.39,abs(abs(p.x)-.92))) * (1 - smoothstep(8, 10, p.z));
                    float pool = .69*Basin(p.xz*float2(1.17,.66)+2.33)
                        + .22*Basin(p.xz*3.21) + .16*arm.r - .08*arm.g;
                    wet = _Street * smoothstep(.555,.69,pool+.095*rut+.084*damp);
                    stone.albedo *= 1 - .30*wet - .065*rut;
                    stone.normalTS.xy *= 1 - .80*wet;
                    stone.smoothness = lerp(clamp(stone.smoothness,.30,.61),.82h,wet);
                }
            }
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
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
                BellSurface(p, n, stone, u, v, wet);
                if (wet > 0)
                {
                    float3 view = SafeNormalize(GetWorldSpaceViewDir(p));
                    float3 water = normalize(n + float3(stone.normalTS.x,0,stone.normalTS.y)*.38);
                    float3 ray = reflect(-view,water);
                    half fresnel = pow(1 - saturate(dot(view,water)),4);
                    half3 sky = half3(.32,.36,.44) * smoothstep(.2,1,ray.y - abs(ray.x)*1.9 + .6);
                    half3 fire = Glint(p,ray,float3(-4.08,3.6,4.97))
                               + Glint(p,ray,float3(4,2.36,-.45)) + Glint(p,ray,float3(4,2.36,4.4))
                               + Glint(p,ray,float3(5,4.01,6));
                    // Local lamp sheen supplements the reflection probe without replacing its radiance.
                    half glancing = smoothstep(.01h,.18h,ray.y);
                    stone.emission += wet * glancing * ((.025h + fresnel*.28h)*sky
                        + .32h*min(fire,half3(.78h,.37h,.12h)));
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
                BellSurface(i.positionWS, normalize(i.normalWS), stone, u, v, wet);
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
