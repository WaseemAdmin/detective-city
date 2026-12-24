"""Local RainyClose finishes. Reuse DC016 graph construction, never edit its assets."""
import unreal as ue

from finishes import Finish, GRAPH, LIB, TOOLS, import_one


ROOT = "/Game/RainyCloseAssets/Street"
OLD = "/Game/OldTownAssets/"


def save_new(asset):
    if not asset.get_path_name().startswith(ROOT + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Unable to save new street asset {asset}")


class Surface(Finish):
    def __init__(self, name):
        self.material = TOOLS.create_asset(name, ROOT + "/Materials", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError(f"Cannot create {name}")

    def finish(self):
        GRAPH.recompile_material(self.material)
        save_new(self.material)
        return self.material

    def lit(self, color, glow, rough=.42):
        light = self.node(ue.MaterialExpressionConstant3Vector, -460, 275,
                          constant=ue.LinearColor(*glow, 1))
        self.output(light, ue.MaterialProperty.MP_EMISSIVE_COLOR)
        return self.solid(color, rough, .33)


def textures(scan):
    maps = {}
    for channel in ("color", "normal", "arm"):
        folder = OLD + f"Scans/{scan}_{channel}"
        path, = LIB.list_assets(folder, recursive=True, include_folder=False)
        maps[channel] = LIB.load_asset(path)
    return maps, 2.4 if scan == "cobble" else 3.8


def paving(actors, path):
    scans = textures("cobble")
    layers = {}
    for name, tint, low, span, spec in (
            ("Damp", (.69, .66, .64), .17, .39, .35),
            ("Rain", (.49, .49, .50), .105, .31, .46),
            ("Water", (.36, .40, .44), .075, .17, .52),
            ("Basalt", (.40, .44, .49), .16, .33, .39)):
        layers[name] = Surface(name).surface(scans, 2.4, tint, low, span, spec)
    mesh = import_one(path, ROOT + "/Mesh", ue.StaticMesh)
    system = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = system.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        system.set_nanite_settings(mesh, settings, True)
        save_new(mesh)
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator(yaw=90))
    actor.set_actor_label("Worn granite courses")
    component = actor.get_component_by_class(ue.StaticMeshComponent)
    if component.get_num_materials() != len(layers):
        raise RuntimeError("Missing new road batches")
    for i in range(len(layers)):
        name = mesh.get_material(i).get_name().split("Road_")[-1]
        component.set_material(i, layers[name])


def palette():
    return {
        "Warm_Lamp": Surface("GasMantle").lit((1, .84, .6), (3950, 2080, 685)),
        "Warm_Pane": Surface("LamplitPane").lit((.46, .22, .08), (290, 109, 29)),
        "Ivory": Surface("Enamel").lit((.87, .77, .59), (64, 46, 22)),
        "RainSetts": LIB.load_asset(OLD + "Finishes/RemoveStandIn"),
        "Gutter": LIB.load_asset(OLD + "Finishes/RemoveStandIn"),
        "Wax": Surface("SealLetter").lit((.73, .045, .023), (60, 6, 2), .34),
        "Red": Surface("OxideRed").solid((.33, .016, .009), .4, .25),
        "Oak": Surface("Oak").solid((.043, .020, .013), .42, .30),
        "Ink": Surface("Ink").solid((.014, .012, .012), .6, .22),
        "Verdigris": Surface("Verdigris").solid((.024, .077, .073), .39, .35),
        "Amber": Surface("Amber").lit((.41, .18, .05), (155, 67, 25)),
        "Oriel": Surface("Oriel").lit((.56, .26, .08), (435, 215, 72)),
        "Wick": Surface("Wick").lit((1, .86, .65), (5100, 3250, 1250)),
        "Brass": LIB.load_asset("/Game/PavedBlock/Paved/Materials/Brass"),
        "Iron": LIB.load_asset("/Game/PavedBlock/Paved/Materials/Iron"),
        "Slate": LIB.load_asset(OLD + "Finishes/RoofSlate"),
        "Stone": LIB.load_asset(OLD + "Finishes/WeatheredWall"),
    }


def relight_blocks(actors, materials):
    masked = 0
    windows = 0
    for actor in actors.get_all_level_actors():
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        if not component:
            continue
        label = actor.get_actor_label()
        loc = actor.get_actor_location()
        if label == "UpperClose_000_cobble":
            # Keep the seam bed beneath the new geometry, including the gutters.
            actor.set_actor_location(ue.Vector(loc.x, loc.y, loc.z-5.8), False, True)
        if label.startswith("UpperClose_") and label.endswith("_glass"):
            index = int(label.split("_")[1])
            if index % 7 in (1, 4):
                component.set_material(0, materials["Amber" if index % 2 else "Oriel"])
                windows += 1
        mesh = component.get_editor_property("static_mesh")
        if not mesh or mesh.get_name() != "OpenStreet":
            continue
        for i in range(component.get_num_materials()):
            name = component.get_material(i).get_name()
            if name in ("RainSetts", "Gutter"):
                if abs(loc.x) > .1:
                    continue
                masked += 1
            elif name not in ("Warm_Lamp", "Warm_Pane", "Ivory", "Wax", "Red"):
                continue
            component.set_material(i, materials[name])
    if masked != 2:
        raise RuntimeError(f"Expected two original foreground pavement slots, got {masked}")
    ue.log(f"RainyClose road slots replaced {masked}, warm distant panes {windows}")
