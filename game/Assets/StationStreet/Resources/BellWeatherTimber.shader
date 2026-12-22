Shader "DetectiveCity/BellWeatherTimber"
{
    Properties
    {
        [MainTexture] _BaseMap("Colour", 2D) = "white" {}
        [MainColor] _BaseColor("Paint wash", Color) = (1,1,1,1)
        [Normal] _BumpMap("Normal", 2D) = "bump" {}
        _BumpScale("Relief", Float) = 1
        _OcclusionMap("Occlusion roughness metal", 2D) = "white" {}
        _Metres("Tile width", Float) = 1.1
        _Smoothness("Polish", Float) = 0.42
        _GrainTurn("Turn grain by a quarter turn", Float) = 0
        [HideInInspector] _Timber("Timber finish", Float) = 1
        [HideInInspector] _Street("Road surface", Float) = 0
        [HideInInspector] _Cull("Cull", Float) = 2
        [HideInInspector] _Cutoff("Alpha cutoff", Float) = 0.5
        [HideInInspector] _EmissionColor("Emission", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        UsePass "DetectiveCity/BellWeatherStone/ForwardLit"
        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
        UsePass "DetectiveCity/BellWeatherStone/Meta"
    }
}
