"""Sprite shading for actual moving particles. No clock or position displacement."""


OPACITY = """
float3 p = DcWorld.xyz;
float grade = .04*p.x - .015*abs(p.y);
float curb = smoothstep(297,304,abs(p.y));
float above = p.z - grade - 14.0*curb;
float nearFade = smoothstep(153,344,DcDepth);
float bottom = smoothstep(2,26,above);
float top = 1.0-smoothstep(530,622,above);
float2 uv = abs(DcUV*2.0-1.0);
float stroke = (1.0-smoothstep(.04,.97,uv.x)) * (1.0-smoothstep(.25,1.0,uv.y));
float beam = smoothstep(210,419,p.y) * smoothstep(30,170,p.x) * (1.0-smoothstep(600,770,p.x));
return (.26+.125*beam)*stroke*nearFade*bottom*top;
"""

COLOR = """
float3 p = DcWorld.xyz;
float3 shop = (p-float3(clamp(p.x,205,565),501,219))/float3(219,248,241);
float3 lamp = (p-float3(-300,-343,293))/float3(183,167,197);
float warmth = 1.0-smoothstep(.05,1.0,min(dot(shop,shop),dot(lamp,lamp)));
return lerp(float3(415,560,765),float3(1850,1010,350),warmth);
"""


def build(ue, material, graph):
    material.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("used_with_niagara_sprites", True)
    world = graph._node("WorldPosition", -900, -240), ""
    depth = graph._node("PixelDepth", -900, 50), ""
    uv = graph._node("TextureCoordinate", -900, 260), ""
    tint = graph._shader("Window and lantern scatter", COLOR, 3, -470, -300, DcWorld=world)
    alpha = graph._shader("Depth and paving fade", OPACITY, 1, -470, 80,
                          DcWorld=world, DcDepth=depth, DcUV=uv)
    mp = ue.MaterialProperty
    for (node, pin), prop in ((tint, mp.MP_EMISSIVE_COLOR), (alpha, mp.MP_OPACITY)):
        if not graph.edit.connect_material_property(node, pin, prop):
            raise RuntimeError(f"Rain material connection failed at {prop}")
    graph.edit.recompile_material(material)
