"""Recessed shop fittings, glazing and weathered materials for the new frontage."""
import unreal as ue

from finishes import LIB, import_one
from vapour import MP, ROOT, Treatment, save


TIMBER = {
    "Wood_Claret": (.61, .095, .052), "Wood_Faded": (.88, .31, .12),
    "Wood_Oak": (.48, .223, .09), "Wood_Verdigris": (.076, .31, .21),
}


class Cabinet(Treatment):
    def wood(self, tint):
        tex = LIB.load_asset("/Game/PavedBlock/Paved/Textures/Paved_texture_4")
        uv = self.expr("TextureCoordinate", u_tiling=2., v_tiling=2.)
        grain = self.expr("TextureSample", texture=tex, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR)
        self.connect(uv, grain, "UVs")
        self.output(self.mul(grain, self.rgb(*tint)), MP.MP_BASE_COLOR)
        self.constant(.39, MP.MP_ROUGHNESS, 0)
        self.constant(.36, MP.MP_SPECULAR, 145)
        return self.finish()

    def brass(self, bright):
        self.constant(.71 if bright else .62, MP.MP_METALLIC, 255)
        # A soft retained warm response helps the fine hour marks in the recess.
        radiance = (39, 21, 5) if bright else (9, 4, 1)
        self.output(self.rgb(*radiance), MP.MP_EMISSIVE_COLOR)
        return self.solid((.86, .54, .17) if bright else (.49, .24, .061), .24 if bright else .38, .44)

    def backing(self):
        world = self.expr("WorldPosition")
        grain = self.noise(self.mul(world, self.rgb(.22, 1.4, .11)), 11., 2)
        level = self.saturate(self.add(self.mul(self.axis(world, 2), .007), -.60))
        value = self.add(self.add(self.mul(level, .79), .18), self.mul(grain, .26))
        self.output(self.mul(value, self.rgb(207, 72, 12)), MP.MP_EMISSIVE_COLOR)
        return self.solid((.184, .067, .021), .56, .26)

    def glazing(self):
        # A weak view-dependent image of two real lamps in the pane. No
        # refraction offset on the clocks, the door has a separate slot.
        eye = self.expr("CameraVectorWS")
        ray = self.mul(eye, self.rgb(-1, 1, -1))
        world = self.expr("WorldPosition")
        masks = []
        for xyz in ((-300, -343, 293), (970, 343, 343.8)):
            direction = self.op("Normalize", self.op("Subtract", self.rgb(*xyz), world))
            dot = self.op("DotProduct", direction, ray)
            masks.append(self.saturate(self.mul(self.add(dot, -.9974), 385.)))
        highlight = self.add(*masks)
        grazing = self.op("OneMinus", self.op("Abs", self.axis(eye, 1)))
        streak = self.noise(self.mul(world, self.rgb(1, 1, .075)), 4.7, 2)
        base = self.add(self.add(self.mul(grazing, .20), .079), self.mul(streak, .085))
        alpha = self.add(base, self.mul(highlight, .19))
        colour = self.add(self.rgb(64, 87, 124), self.mul(highlight, self.rgb(522, 281, 88)))
        return self.translucent(alpha, colour)


def frontage(actors, path):
    mesh = import_one(path, ROOT+"/Frontage", ue.StaticMesh)
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        save(mesh)
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator())
    actor.set_actor_label("GaslightClose frontage")
    centre, extent = actor.get_actor_bounds(False)
    if abs(centre.y) > 85 and abs(centre.x) < 70:
        actor.set_actor_rotation(ue.Rotator(yaw=90), False)
        centre, extent = actor.get_actor_bounds(False)
    if abs(centre.y) > 70 or not (450 < extent.y < 565 and 800 < extent.x < 970):
        raise RuntimeError(f"Unexpected frontage {centre} +/- {extent}")
    ue.log(f"GaslightClose frontage bounds {centre} +/- {extent}")
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    part.set_cast_shadow(False)
    palette = {}
    for i in range(part.get_num_materials()):
        key = mesh.get_material(i).get_name()
        if key.startswith(("Stone_", "Iron_")):
            material = LIB.load_asset("/Game/BellCloseAssets/Masonry/" + key)
        elif key in TIMBER:
            material = Cabinet(key).wood(TIMBER[key])
        elif key.startswith("Brass_"):
            material = Cabinet(key).brass(key == "Brass_Bright")
        elif key.startswith("Amber_"):
            material = Cabinet(key).lit((.46, .22, .09), (209, 99, 32))
        else:
            raise RuntimeError(f"Unexpected frontage slot {key}")
        if not material:
            raise RuntimeError(f"Missing material {key}")
        part.set_material(i, material)
        palette[key] = material
    ue.log(f"GaslightClose assigned {len(palette)} frontage materials")
    return palette


def display(actors, palette):
    panes = []
    for actor in actors.get_all_level_actors():
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        if not component:
            continue
        mesh = component.get_editor_property("static_mesh")
        if mesh and mesh.get_name() == "StairStreet":
            panes.extend((component, i) for i in range(component.get_num_materials())
                         if mesh.get_material(i).get_name() == "Slot_Glass_Display")
    (component, index), = panes
    component.set_material(index, Cabinet("PolishedGlass", True).glazing())
    cube = LIB.load_asset("/Engine/BasicShapes/Cube")

    def panel(mat, x, y, z, width, depth, height):
        board = actors.spawn_actor_from_object(cube, ue.Vector(x, y, z), ue.Rotator())
        board.set_actor_label("GaslightClose cabinet")
        board.set_actor_scale3d(ue.Vector(width/100, depth/100, height/100))
        part = board.get_component_by_class(ue.StaticMeshComponent)
        part.set_cast_shadow(False)
        part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        part.set_material(0, mat)

    # Keep 1.5 cm behind even the deepest new case and screen the flat pane.
    panel(Cabinet("Lacquer").backing(), 405, 566.5, 187.2, 469, 2, 170)
    for x in range(187, 638, 31):
        panel(palette["Wood_Oak"], x, 564.5, 187.2, 1.9, 1.9, 170)
    for z in (118, 205, 233, 255):
        panel(palette["Wood_Claret"], 405, 563.6, z, 469, 2.2, 3.2)
        panel(palette["Brass_Worn"], 405, 562.2, z+1, 469, .6, .6)
    ue.log("GaslightClose display glass, brass fittings and panelled recess")
