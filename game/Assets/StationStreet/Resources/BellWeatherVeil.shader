Shader "DetectiveCity/BellWeatherVeil"
{
    Properties { _Seconds("Street clock", Float) = 0 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+25" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Seconds;
            CBUFFER_END
            struct Input { float3 pos:POSITION; float2 corner:TEXCOORD0; float2 kind:TEXCOORD1; };
            struct Varying { float4 pos:SV_POSITION; float2 local:TEXCOORD0; half4 tint:COLOR; float2 phase:TEXCOORD1; };
            Varying Vert(Input v)
            {
                Varying o;
                float3 p = TransformObjectToWorld(v.pos);
                float3 right = UNITY_MATRIX_V[0].xyz;
                float3 up = UNITY_MATRIX_V[1].xyz;
                float phase = v.kind.y;
                float distanceToEye = length(p - _WorldSpaceCameraPos);
                o.local = v.corner;
                if (v.kind.x < .5)
                {
                    float t = frac(phase + _Seconds * (.87 + phase * .29));
                    p += float3(.53*(t-.5), 8.5*(1-t), .27*t);
                    p += right * (.0045*v.corner.x) + float3(-.004,.068,-.002)*v.corner.y;
                    float fade = smoothstep(.85,3,distanceToEye)*(1-smoothstep(9,22,distanceToEye));
                    o.tint = half4(.55,.68,.82,.22 * fade);
                }
                else if (v.kind.x < 1.5)
                {
                    float t = frac(phase + _Seconds * .107);
                    p += float3(-6*t*t, 5.8*t, .67*sin(4*t+phase));
                    p += (right*v.corner.x + up*v.corner.y) * (.44 + t*2.34);
                    o.tint = half4(.26,.275,.31,.19*(1-t)*smoothstep(0,.1,t));
                }
                else if (v.kind.x > 2.5)
                {
                    float wind = sin(phase * 6.28 + _Seconds * .32);
                    p += right*v.corner.x*3.6 + up*v.corner.y*1.06 + float3(.91*wind,0,0);
                    o.tint = half4(.48,.59,.68,.102*smoothstep(4,11,distanceToEye));
                }
                else
                {
                    p += SafeNormalize(_WorldSpaceCameraPos - p) * .27;
                    p += (right*v.corner.x + up*v.corner.y) * 1.46;
                    o.tint = half4(1,.49,.14,.29*smoothstep(.65,2,distanceToEye));
                }
                o.phase = v.kind;
                o.pos = TransformWorldToHClip(p);
                return o;
            }

            half4 Frag(Varying i):SV_Target
            {
                float r = saturate(1 - dot(i.local,i.local));
                if (i.phase.x > 1.5 && i.phase.x < 2.5) r = pow(r, 4) * .68 + pow(r, 19)*.32;
                else if (i.phase.x > .5)
                {
                    float2 q = i.local*5 + i.phase.y*16 + _Seconds*.2;
                    float wave = sin(q.x + sin(q.y*1.4)) * cos(q.y + sin(q.x*.65));
                    r *= r * (.67 + .31*wave);
                }
                return half4(i.tint.rgb, i.tint.a * r);
            }
            ENDHLSL
        }
    }
}
