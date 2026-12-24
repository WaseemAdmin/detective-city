"""Original procedural Blender preview finishes, with metric noise and nap."""
import bpy


SURFACES = {
    # Linear reflectance, roughness, grain frequency per metre, bump height in mm.
    "Wool":((.039,.037,.042),.83,485,.36),
    "Facing":((.025,.024,.027),.68,545,.23),
    "Twill":((.095,.071,.061),.74,635,.19),
    "Serge":((.048,.047,.049),.81,600,.28),
    "Linen":((.74,.703,.595),.67,920,.11),
    "Calf":((.048,.024,.018),.34,360,.16),
    "Sole":((.023,.014,.009),.61,150,.25),
    "Hide":((.154,.063,.029),.42,210,.31),
    "Welt":((.282,.148,.056),.57,300,.13),
    "Felt":((.022,.019,.018),.91,555,.31),
    "Ribbon":((.017,.014,.011),.38,865,.08),
    "Horn":((.069,.046,.026),.27,105,.09),
    "Brass":((.51,.252,.07),.36,220,.065),
}


def make(name,colour,rough,scale,height):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*colour,1)
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = .83 if name=="Brass" else 0
    if name in ("Wool","Serge","Felt","Twill"):
        shader.inputs["Sheen Weight"].default_value = .19
    uv = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    for stop,factor in zip(ramp.color_ramp.elements,(.32,1.77)):
        stop.color = (*(c*factor for c in colour),1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .4
    bump.inputs["Distance"].default_value = height/1000
    tree.links.new(uv.outputs["UV"],noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
    tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
    tree.links.new(ramp.outputs["Color"],shader.inputs["Base Color"])
    tree.links.new(bump.outputs["Normal"],shader.inputs["Normal"])
    return mat


def finishes():
    return {key:make(key,*values) for key,values in SURFACES.items()}
