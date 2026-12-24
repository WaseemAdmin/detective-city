"""Layer the court scan on four copies of WatchClose's animated road materials."""
from hashlib import sha256
from math import isfinite
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
ROAD = runpy.run_path(str(HERE.parents[1] / "DC019/Road/road.py"))
CODE = runpy.run_path(str(HERE / "granite.py"))
LEVEL = "/Game/ClockmakerCourt.ClockmakerCourt:PersistentLevel"
DEST = "/Game/ClockmakerCourtAssets/Surface"
BASE = "/Game/WatchCloseAssets/Street"
SCAN_DIR = Path("D:/Hackathon/Assets/DC021")


def _target(ue, actors):
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != LEVEL:
        raise RuntimeError("Court materials require the active ClockmakerCourt copy")
    if ue.EditorAssetLibrary.does_directory_exist(DEST):
        raise FileExistsError("Surface must be a fresh destination")
    actor, = [a for a in actors.get_all_level_actors()
              if a.get_path_name().startswith(LEVEL + ".")
              and a.get_actor_label() == "Worn granite courses"]
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    if part.get_editor_property("static_mesh").get_path_name() != ROAD["_COURSES"]:
        raise RuntimeError("Unexpected granite mesh")
    slots = {}
    for i in range(part.get_num_materials()):
        mat = part.get_material(i)
        name = mat.get_name()
        key = name.removeprefix("Wet_")
        if (key in slots or name != "Wet_" + key or
                mat.get_path_name() != f"{BASE}/{name}.{name}"):
            raise RuntimeError(f"Unexpected WatchClose material {name}")
        slots[key] = (i, mat)
    if slots.keys() != ROAD["_FINISHES"].keys():
        raise RuntimeError("Expected all four WatchClose finishes")
    return part, slots


def _verified_paths(scan):
    size = scan["tile_m"]
    if (scan.get("license") != "CC0" or scan["normal_y"] not in ("GL", "DX")
            or len(size) != 2 or not all(isfinite(d) and d > 0 for d in size)):
        raise ValueError("Check paving licence, tile scale and normal convention")
    files = {}
    for key in ("color", "normal", "roughness"):
        path = Path(scan[key]).resolve(strict=True)
        if (not path.is_relative_to(SCAN_DIR.resolve()) or path.suffix.lower() not in (".jpg", ".png")
                or sha256(path.read_bytes()).hexdigest() != scan["sha256"][key].lower()):
            raise ValueError(f"Unverified paving {key}")
        files[key] = path
    return files


def _save(ue, asset):
    if not asset.get_path_name().startswith(DEST + "/") or not ue.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError(f"Could not save an isolated court asset {asset}")


def _texture(ue, key, path, flip):
    lib = ue.EditorAssetLibrary
    folder = DEST + "/Scans/" + key
    task = ue.AssetImportTask()
    for prop, value in dict(filename=str(path), destination_path=folder, automated=True,
                            replace_existing=False, save=True).items():
        task.set_editor_property(prop, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    name, = lib.list_assets(folder, recursive=True, include_folder=False)
    tex = lib.load_asset(name)
    if not isinstance(tex, ue.Texture2D) or not tex.get_path_name().startswith(folder + "/"):
        raise RuntimeError("Expected one new court scan texture")
    compression = ue.TextureCompressionSettings
    modes = dict(normal=compression.TC_NORMALMAP, color=compression.TC_DEFAULT,
                 roughness=compression.TC_GRAYSCALE)
    tex.set_editor_property("compression_settings", modes[key])
    tex.set_editor_property("srgb", key == "color")
    if key == "normal":
        tex.set_editor_property("flip_green_channel", flip)
    _save(ue, tex)
    return tex


class CourtGraph(ROAD["_WetGraph"]):
    def _grain(self, maps, scan, world):
        sampler = self.ue.MaterialSamplerType
        uv = self._shader("Surveyed tile", CODE["scan_uv"](scan["tile_m"]), 2,
                          -2080, 1310, DcWorld=world)
        color = self._sample(maps["color"], sampler.SAMPLERTYPE_COLOR, uv, -1790, 1180)
        relief = self._sample(maps["normal"], sampler.SAMPLERTYPE_NORMAL, uv, -1790, 1510)
        if "roughness" in maps:
            linear = getattr(sampler, "SAMPLERTYPE_LINEAR_GRAYSCALE", None)
            if linear is None:
                linear = sampler.SAMPLERTYPE_LINEARGRAYSCALE
            rough = self._sample(maps["roughness"], linear, uv, -1790, 1840)[0], "R"
        else:
            rough = self._sample(maps["arm"], sampler.SAMPLERTYPE_MASKS, uv, -1790, 1840)[0], "G"
        # A stride-32 survey of the 4K map gave median .941, IQR .937-.945.
        center, gain = (.941, 8.) if scan["id"] == "cobblestone_pavement" else (.54, 1.65)
        grain = self._shader("Stone interiors", CODE["GRAIN"], 4, -1410, 1320,
                             DcColor=color, DcRelief=relief, DcRough=rough,
                             DcMedian=(self._node("Constant", -1730, 2210, r=center), ""),
                             DcGain=(self._node("Constant", -1730, 2360, r=gain), ""))
        return grain, relief

    def _layer(self, prop, key, width, row, **inputs):
        old = self.edit.get_material_property_input_node(self.mat, prop)
        if not old:
            raise RuntimeError(f"Missing inherited {key} graph")
        # These four WatchClose outputs are single-output Custom expressions.
        node, pin = self._shader("Court " + key, CODE[key], width, 80, row,
                                 DcOld=(old, ""), **inputs)
        if not self.edit.connect_material_property(node, pin, prop):
            raise RuntimeError(f"Could not attach court {key}")

    def coat(self, maps, scan, moisture):
        world = self._node("WorldPosition", -2390, 1350), ""
        grain, relief = self._grain(maps, scan, world)
        field = self._shader("Court drainage", CODE["FIELD"], 4, -870, 1200, DcWorld=world,
                             DcGrain=grain, DcWet=(self._node("Constant", -1310, 1630, r=moisture), ""))
        mp = self.ue.MaterialProperty
        self._layer(mp.MP_BASE_COLOR, "ALBEDO", 3, -870, DcField=field, DcGrain=grain)
        self._layer(mp.MP_ROUGHNESS, "ROUGHNESS", 1, -520, DcField=field, DcGrain=grain)
        self._layer(mp.MP_NORMAL, "NORMAL", 3, -170, DcField=field, DcRelief=relief)
        self._layer(mp.MP_EMISSIVE_COLOR, "LIGHT", 3, 240, DcField=field, DcGrain=grain)
        self.edit.recompile_material(self.mat)


def apply_court(actors, scans):
    """Run once in ClockmakerCourt. Art owns level saving and inspection."""
    import unreal as ue

    part, slots = _target(ue, actors)
    scan = scans["paving"]
    if scan is None:
        scan = dict(id="cobblestone_floor_02", tile_m=[2.4, 2.4], normal_y="GL")
        maps = ROAD["_scans"](ue)
    else:
        paths = _verified_paths(scan)
        maps = {key: _texture(ue, key, path, scan["normal_y"] == "GL") for key, path in paths.items()}
    changes = []
    replacements = {}
    for key, (index, old) in slots.items():
        target = DEST + "/Court_" + key
        copy = ue.EditorAssetLibrary.duplicate_asset(BASE + "/" + old.get_name(), target)
        if not isinstance(copy, ue.Material) or copy.get_path_name() != target + ".Court_" + key:
            raise RuntimeError(f"Expected an isolated {key} copy")
        CourtGraph(ue, copy).coat(maps, scan, ROAD["_FINISHES"][key][0])
        _save(ue, copy)
        replacements[index] = copy
        changes.append(dict(slot=index, before=old.get_path_name(), after=copy.get_path_name()))
    for index, material in replacements.items():
        part.set_material(index, material)
        if part.get_material(index) != material:
            raise RuntimeError(f"Failed to assign court material {index}")
    return dict(actor="Worn granite courses", paving=scan["id"], tile_m=scan["tile_m"],
                normal_y=scan["normal_y"], inherited="cobblestone_floor_02",
                textures={k: t.get_path_name() for k, t in maps.items()}, slots=changes)
