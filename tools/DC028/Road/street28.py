"""One-shot Unreal integration. Only the two inherited road components are changed."""
import runpy
from pathlib import Path

import unreal as ue
from stock28 import ROOT, HOME, sources, digest, verified_meshes

TOOLS = Path(__file__).resolve().parents[2]
IMPORT = runpy.run_path(str(TOOLS / "DC016/Art/finishes.py"))["import_one"]
Graph = runpy.run_path(str(TOOLS / "DC019/Road/road.py"))["_WetGraph"]
LIB = ue.EditorAssetLibrary
DEST = "/Game/DC028Road"
LEVEL = "/Game/BenchmarkSutherlandPassage"
S = ue.MaterialSamplerType
P = ue.MaterialProperty


def persist(asset):
    if not asset.get_path_name().startswith(DEST + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(asset.get_path_name())
    return asset


def texture(path, folder, kind):
    tex = IMPORT(path, folder, ue.Texture2D)
    if kind == "nor_dx":
        tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("flip_green_channel", False)
    elif kind != "diff":
        tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property("srgb", kind == "diff")
    return persist(tex)


# A thin film follows the measured crown. Local low points fill first.
FILM = """
float x = SurveyPos.x;
float y = SurveyPos.y;
float verge = exp(-pow(abs(y-254.-14.*sin(.024*x))/34.,2.));
float track = exp(-pow(abs(abs(y)-91.-6.*sin(.019*x))/31.,2.));
float patch = .17*sin(.047*x+.023*y)+.13*cos(.038*y-.021*x)+.07*sin(.105*y+.062*x);
float fill = .04+.51*verge+.24*track+patch+(Cloud-.6)*1.5;
return smoothstep(-.08,.14,fill-Relief);
"""


class SurveyFinish(Graph):
    def build(self, scans, limits, flags):
        uv = self._node("TextureCoordinate", -2100, -180), ""
        world = self._node("WorldPosition", -2050, 670), ""
        color = self._sample(scans["diff"], S.SAMPLERTYPE_COLOR, uv, -1630, -800)
        normal = self._sample(scans["nor_dx"], S.SAMPLERTYPE_NORMAL, uv, -1630, -470)
        rough = self._sample(scans["rough"], S.SAMPLERTYPE_MASKS, uv, -1630, -120)[0], "R"
        disp = self._sample(scans["disp"], S.SAMPLERTYPE_MASKS, uv, -1630, 200)[0], "R"
        broad = self._shader("Cross course", "return float2(W.x+W.y,W.y-W.x)/773.;",
                             2, -1620, 740, W=world)
        cloud = self._sample(scans["disp"], S.SAMPLERTYPE_MASKS, broad, -1150, 730)[0], "R"
        low, high = limits
        height = self._shader("Stone crown", f"return saturate((H-{low})/{high-low});",
                              1, -1130, 180, H=disp)
        film = self._shader("Local film", FILM, 1, -730, 280, Relief=height, SurveyPos=world, Cloud=cloud)
        tint = "float3(.43,.58,.74)" if flags else "float3(.57,.64,.76)"
        base = self._shader("Wet mineral", f"""
return Stone*{tint}*clamp(1.+(Grain-.61)*1.55,.65,1.3)*(1.-.24*Water);
""", 3, -300, -810, Stone=color, Water=film, Grain=cloud)
        # Roughness in this road source is almost uniformly high. Keep its residual
        # detail but let measured height and the water film drive most of the response.
        rough_code = ("return lerp(clamp(.17+.34*R-.11*Ht,.24,.63),.19,Wet);" if flags else
                      "return lerp(clamp(.35+.35*(R-.94)-.16*Ht,.155,.51),.078,Wet);")
        gloss = self._shader("Rain roughness", rough_code, 1, -300, -440, R=rough, Ht=height, Wet=film)
        bump = self._shader("Flooded joints",
                            "return normalize(float3(N.xy*lerp(.83,.065,Wet),max(.48,N.z)));",
                            3, -300, -100, N=normal, Wet=film)
        for prop, socket in [(P.MP_BASE_COLOR, base), (P.MP_ROUGHNESS, gloss), (P.MP_NORMAL, bump)]:
            if not self.edit.connect_material_property(*socket, prop):
                raise RuntimeError(prop)
        self.edit.recompile_material(self.mat)
        return persist(self.mat)


def components():
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve() != HOME / "Stage":
        raise RuntimeError("Unexpected project")
    current = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level().get_path_name()
    if not current.startswith(LEVEL + ".") or LIB.does_directory_exist(DEST):
        raise RuntimeError("Expected a fresh DC028 map and unused road namespace")
    targets = {}
    for actor in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors():
        if isinstance(actor, ue.StaticMeshActor):
            c = actor.get_component_by_class(ue.StaticMeshComponent)
            mesh = c.get_editor_property("static_mesh")
            if mesh and mesh.get_name() in ("WornCourses", "CutBed"):
                if mesh.get_name() in targets or actor.actor_has_tag("MuirBlock"):
                    raise RuntimeError(actor.get_actor_label())
                targets[mesh.get_name()] = c
    if len(targets) != 2:
        raise RuntimeError("Expected both DC027 road components")
    return targets


def replace(component, name, spec, record):
    path = ROOT / (name + ".glb")
    if digest(path) != record["sha"]:
        raise RuntimeError(name)
    folder = DEST + "/" + name
    mesh = IMPORT(path, folder + "/Geometry", ue.StaticMesh)
    system = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = system.get_nanite_settings(mesh)
    if not settings.enabled:
        settings.enabled = True
        system.set_nanite_settings(mesh, settings, True)
        persist(mesh)
    scans = {k: texture(v, folder + "/" + k, k) for k, v in spec.items() if k != "cm"}
    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_" + name, folder, ue.Material, ue.MaterialFactoryNew())
    usage = next(getattr(ue.MaterialUsage, k) for k in dir(ue.MaterialUsage) if k.upper().endswith("NANITE"))
    ue.MaterialEditingLibrary.set_base_material_usage(mat, usage, True)
    SurveyFinish(ue, mat).build(scans, record["height"], name == "Flags28")
    component.modify()
    component.set_static_mesh(mesh)
    component.set_editor_property("override_materials", [])
    component.set_material(0, mat)
    centre, extent = component.get_owner().get_actor_bounds(False)
    expected = (250, 750, 300) if name == "Setts28" else (11, 413, 438)
    measured = [centre.x, extent.x, extent.y]
    if component.get_num_materials() != 1 or component.get_material(0) != mat or abs(centre.y) > 1 or any(
            abs(a-b) > 1 for a, b in zip(expected, measured)):
        raise ValueError(f"{name} axes or binding: {centre} {extent}")
    return dict(mesh=mesh.get_path_name(), material=mat.get_path_name(), bounds=measured,
                tile_cm=spec["cm"], triangles=record["triangles"],
                scans={k: digest(v) for k, v in spec.items() if k != "cm"})


def install():
    targets = components()
    records = verified_meshes()
    specs = sources()
    return {new: replace(targets[old], new, specs[new], records[new])
            for old, new in (("WornCourses", "Setts28"), ("CutBed", "Flags28"))}
