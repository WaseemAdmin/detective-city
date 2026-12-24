"""Check the serialized pose and framing offline with Blender's Python and -B."""
from math import atan, degrees, radians, tan
from types import SimpleNamespace
import runpy
import sys
from unittest.mock import MagicMock, patch

from prepare import (ANCHOR, HERE, STREET, Workshop, geometry, np, paving,
                     sha256, source, surface_at)


def project(points, script):
    pitch = radians(script["PITCH"])
    x, y, z = (points - script["VIEW"]).T
    depth = x*np.cos(pitch) + z*np.sin(pitch)
    assert depth.min() > 200
    focal = 960/tan(radians(script["FOV"]/2))
    assert abs(degrees(2*atan(540/focal)) - 54) < .001
    return np.column_stack((960 + focal*y/depth,
                            540 - focal*(z*np.cos(pitch) - x*np.sin(pitch))/depth))


def verify_pose(script):
    model = script["MODEL"]
    assert sha256(model.read_bytes()).hexdigest() == script["DIGEST"]
    hero = Workshop(model)
    original = source("BellCloseFrames/StairStreet.glb", STREET)
    assert len(hero.parts) == 3 and len(hero.doc["nodes"]) == 1
    assert [m["name"] for m in hero.doc["materials"]] == ["Hero_Skin", "Hero_Coat", "Hero_Contact"]
    body = []
    for i in (0, 1):
        part, old = hero.parts[i], original.parts[19+i]
        p, n, f = geometry(hero, part)
        assert np.allclose(np.linalg.norm(n, axis=1), 1, atol=.001)
        assert np.array_equal(f, geometry(original, old)[2])
        assert np.array_equal(hero.array(part["attributes"]["TEXCOORD_0"], 2),
                              original.array(old["attributes"]["TEXCOORD_0"], 2))
        body.append(p)
    all_points = np.concatenate(body)
    frame = project(all_points, script)
    print("Body cm", all_points.min(0).round(2), all_points.max(0).round(2))
    print("Screen bounds px", frame.min(0).round(1), frame.max(0).round(1))
    assert frame.min() > 0 and frame[:, 0].max() < 780 and frame[:, 1].max() < 1040
    p, _, f = paving()
    overlay, _, faces = geometry(hero, hero.parts[2])
    assert np.array_equal(faces, f) and np.allclose(overlay-p, [0, 0, .075], atol=.0001)
    pivot = project(np.array([[*ANCHOR, -7.]]), script)[0]
    assert np.allclose(pivot, [495, 935], atol=6)
    print("Boot pivot px", pivot.round(2))
    for side in (-1, 1):
        x, y = (body[1][:, :2]-ANCHOR).T
        low = body[1][(body[1][:, 2] < -5.) & (side*(y+.22*x) > 0)]
        gap = low[:, 2] - surface_at(low[:, :2], p[f])
        near = gap < .25
        print("Boot", side, "min gap cm", round(float(gap.min()), 3), "near vertices", near.sum())
        assert -.2 < gap.min() < .05 and near.sum() >= 3


def verify_scope(script, ue):
    fake = MagicMock()
    levels = ue.get_editor_subsystem.return_value
    levels.get_current_level.return_value.get_path_name.return_value = "/Game/GaslightClose"
    try:
        script["stage_hero"](fake)
    except RuntimeError as err:
        assert "Only WatchClose" in str(err)
    else:
        raise AssertionError("Historic level accepted")
    fake.get_all_level_actors.assert_not_called()
    street = MagicMock()
    part = street.get_component_by_class.return_value
    mesh = part.get_editor_property.return_value
    mesh.get_name.return_value = "StairStreet"
    names = ["Glass_Display", "Daniel_Coat", "Wood", "Daniel_Skin", "Stone"]
    def named(label):
        return SimpleNamespace(get_name=lambda: label)
    mesh.get_material.side_effect = lambda i: named("Slot_" + names[i])
    part.get_material.side_effect = lambda i: named(names[i])
    part.get_num_materials.return_value = len(names)
    slots = script["_street"]([street])
    assert {s[1] for s in slots.values()} == {1, 3}
    print("Mock historic-map rejection and slot selection passed")


if __name__ == "__main__":
    with patch.dict(sys.modules, {"unreal": MagicMock()}):
        data = runpy.run_path(str(HERE/"hero.py"))
        verify_scope(data, data["ue"])
        verify_pose(data)
