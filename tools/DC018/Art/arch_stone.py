"""Use the existing licensed scans at their authored 3.8 metre UV pitch."""
import unreal as ue

from finishes import GRAPH, LIB, TOOLS, import_one
from rainy_surfaces import Surface, textures


ROOT = "/Game/BellCloseAssets"
TINTS = {
    "Stone_Smoke": (.82, .78, .74), "Stone_Ochre": (1., .84, .64),
    "Stone_Soot": (.54, .52, .51), "Stone_Silver": (1.05, 1., .93),
    "Stone_Damp": (.42, .47, .34), "Stone_Key": (1.32, 1.15, .95),
    "Coping_Drip": (.82, .83, .67), "Coping_Tread": (.86, .83, .76),
}


def save(asset):
    if not asset.get_path_name().startswith(ROOT + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Expected a new BellClose package {asset}")


class ArchFinish(Surface):
    def __init__(self, slot):
        self.material = TOOLS.create_asset(slot, ROOT + "/Masonry", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError(f"Could not create {slot}")

    def finish(self):
        GRAPH.recompile_material(self.material)
        save(self.material)
        return self.material

    def forged(self, colour, oxide):
        self.constant(.36 if oxide else .74, ue.MaterialProperty.MP_METALLIC, 300)
        return self.solid(colour, .56 if oxide else .35, .39)


def palette():
    scan = textures("stone")
    materials = {}
    for slot, tint in TINTS.items():
        wet = slot.startswith("Coping") or slot.endswith("Damp")
        roughness = (.105, .39, .44) if wet else (.19, .56, .32)
        materials[slot] = ArchFinish(slot).surface(scan, 3.8, tint, *roughness)
    materials["Iron_Forged"] = ArchFinish("Iron_Forged").forged((.065, .058, .047), False)
    materials["Iron_Oxide"] = ArchFinish("Iron_Oxide").forged((.152, .074, .032), True)
    materials["Glass_Amber"] = ArchFinish("Glass_Amber").lit((1, .61, .22), (4220, 2040, 497))
    return materials


def mesh_for(path):
    mesh = import_one(path, ROOT + "/" + path.stem, ue.StaticMesh)
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        save(mesh)
    return mesh


def attach(component, mesh, materials):
    slots = set()
    for index in range(component.get_num_materials()):
        key = mesh.get_material(index).get_name()
        component.set_material(index, materials[key])
        slots.add(key)
    if slots != set(materials):
        raise RuntimeError(f"Unexpected slots {slots ^ set(materials)}")
    ue.log(f"BellClose {mesh.get_name()} matched {len(slots)} materials")


def install_arch(actors, path):
    mesh = mesh_for(path)
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator())
    actor.set_actor_label("BellClose sandstone vault")
    centre, extent = actor.get_actor_bounds(False)
    if abs(centre.x) < 10 and abs(centre.y + 1039) < 10:
        # CityStudy Interchange sometimes returns (right, -uphill, height).
        actor.set_actor_rotation(ue.Rotator(yaw=90), False)
        centre, extent = actor.get_actor_bounds(False)
    if not (560 < centre.x - extent.x < 600 and 1480 < centre.x + extent.x < 1520
            and abs(centre.y) < 10 and 459 < extent.y < 500 and 627 < centre.z + extent.z < 655):
        raise RuntimeError(f"Bridge transform {centre} +/- {extent}")
    ue.log(f"BellClose vault bounds {centre} +/- {extent}")
    component = actor.get_component_by_class(ue.StaticMeshComponent)
    component.set_cast_shadow(True)
    materials = palette()
    attach(component, mesh, materials)
    # Short returns close the joint between the 465 cm abutments and the
    # 500 cm building line without touching the 100 cm side vault.
    cube = LIB.load_asset("/Engine/BasicShapes/Cube")
    for side in (-1, 1):
        for z, height, mat in ((319, 556, "Stone_Smoke"), (617, 40, "Coping_Drip")):
            block = actors.spawn_actor_from_object(cube, ue.Vector(1339, side*483, z), ue.Rotator())
            block.set_actor_label("BellClose wall return")
            block.set_actor_scale3d(ue.Vector(3.09, .38, height/100))
            part = block.get_component_by_class(ue.StaticMeshComponent)
            part.set_material(0, materials[mat])
            part.set_cast_shadow(False)
