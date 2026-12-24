"""Overcast dusk under the existing fixed-exposure study cameras."""
import unreal as ue


def overcast(actor):
    sun = actor.get_component_by_class(ue.DirectionalLightComponent)
    if sun.get_editor_property("atmosphere_sun_light"):
        # A large source behind cloud, with no direct sun streak on the road.
        pitch, yaw, lux, color = -35, 122, 1760, (.55, .67, 1)
        sun.set_editor_property("light_source_angle", 14.)
        sun.set_editor_property("cast_shadows", True)
        sun.set_editor_property("specular_scale", .08)
    elif actor.get_actor_rotation().yaw > 0:
        pitch, yaw, lux, color = -60, 38, 1560, (.53, .68, 1)
        sun.set_editor_property("specular_scale", .18)
    else:
        pitch, yaw, lux, color = -26, -136, 1220, (.62, .74, 1)
        sun.set_editor_property("specular_scale", .13)
    actor.set_actor_rotation(ue.Rotator(pitch=pitch, yaw=yaw), False)
    sun.set_intensity(lux)
    sun.set_light_color(ue.LinearColor(*color, 1))


def mist(actor):
    fog = actor.get_component_by_class(ue.ExponentialHeightFogComponent)
    fog.set_fog_density(.125)
    fog.set_fog_height_falloff(.36)
    fog.set_second_fog_density(.046)
    fog.set_second_fog_height_offset(-175.)
    fog.set_second_fog_height_falloff(1.7)
    fog.set_start_distance(245.)
    fog.set_fog_inscattering_color(ue.LinearColor(.21, .29, .46, 1))
    fog.set_volumetric_fog(True)
    fog.set_volumetric_fog_scattering_distribution(.12)
    fog.set_volumetric_fog_extinction_scale(1.1)
    fog.set_volumetric_fog_albedo(ue.Color(r=181, g=206, b=246, a=255))
    fog.set_volumetric_fog_distance(8800.)


def lantern(actors, xyz, cd, radius, temperature=2380, spec=.55):
    actor = actors.spawn_actor_from_class(ue.PointLight, ue.Vector(*xyz), ue.Rotator())
    actor.set_actor_label("RainyClose lamp")
    lamp = actor.get_component_by_class(ue.PointLightComponent)
    lamp.set_mobility(ue.ComponentMobility.MOVABLE)
    lamp.set_editor_property("intensity_units", ue.LightUnits.CANDELAS)
    lamp.set_editor_property("use_temperature", True)
    lamp.set_temperature(temperature)
    lamp.set_editor_property("cast_shadows", False)
    lamp.set_editor_property("attenuation_radius", radius)
    lamp.set_editor_property("specular_scale", spec)
    lamp.set_source_radius(19.)
    lamp.set_intensity(cd)
    return lamp


def dusk(actors):
    keys, lamps, cards = 0, 0, 0
    for actor in actors.get_all_level_actors():
        if actor.actor_has_tag("Calibration"):
            # StudyMode unhides every actor with this tag for its second t=0 shot.
            actor.set_editor_property("tags", [])
            actor.set_actor_hidden_in_game(True)
            cards += 1
        if isinstance(actor, ue.DirectionalLight):
            overcast(actor)
            keys += 1
        elif isinstance(actor, ue.SkyLight):
            actor.get_component_by_class(ue.SkyLightComponent).set_intensity(1.05)
        elif isinstance(actor, ue.ExponentialHeightFog):
            mist(actor)
        elif isinstance(actor, ue.PointLight):
            lamp = actor.get_component_by_class(ue.PointLightComponent)
            loc = actor.get_actor_location()
            lamp.set_light_color(ue.LinearColor(1, .49, .19, 1))
            if abs(abs(loc.y)-343) < 1:
                lamp.set_intensity(3650)
                lamp.set_source_radius(27.)
                lamp.set_editor_property("specular_scale", .76)
                lamps += 1
            elif abs(loc.y - 492) < 1:
                lamp.set_intensity(670)
            elif abs(loc.y - 526) < 1:
                lamp.set_intensity(1160)
    if (keys, lamps, cards) != (3, 4, 1):
        raise RuntimeError(f"Unexpected OldTown light/card counts: {keys}, {lamps}, {cards}")
    # Display windows, the clock dial and a soft reflection on Daniel's face.
    for x in (194, 435, 580):
        lantern(actors, (x, 509, 221), 435, 215, 2510, .13)
    lantern(actors, (77, 370, 322), 390, 157, 2650, .19)
    lantern(actors, (182, 431, 198), 555, 241, 3490, .24)
    for x, y in ((-930, -458), (-164, -461), (436, -390), (1075, 463),
                 (1685, -485), (2250, 485), (3060, -485), (-1760, 362), (-2300, -362)):
        lantern(actors, (x, y, 298 + .04*x), 2200, 560)
    ue.log("RainyClose dusk set, one calibration tag removed")
