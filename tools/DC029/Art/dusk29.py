"""Light the playable lane with one shadow key, narrower cool fill and warm practicals."""
import unreal as u
from survey29 import ACT


def values(c,**settings):
    c.modify()
    for k,v in settings.items():
        c.set_editor_property(k,v)


def move(a,p):
    a.modify()
    if not a.set_actor_location(u.Vector(*p),False,True):
        raise RuntimeError(a.get_actor_label())


def key(a):
    c=a.get_component_by_class(u.DirectionalLightComponent)
    if c.get_editor_property("cast_shadows"):
        # A steep, soft source clears the tenement roofs. The low blue sources
        # along the walls remain as weaker bounce through the narrow street.
        a.modify()
        a.set_actor_rotation(u.Rotator(pitch=-64,yaw=168,roll=0),True)
        values(c,intensity=3580.,light_source_angle=4.8,contact_shadow_length=.105,
               indirect_lighting_intensity=1.12,specular_scale=.065,volumetric_scattering_intensity=.59)
    else:
        values(c,intensity=1160. if a.get_actor_rotation().yaw>0 else 815.,
               specular_scale=.026,volumetric_scattering_intensity=.23)


def spill(a):
    c=a.get_component_by_class(u.RectLightComponent)
    # The window is a broad secondary source, clear of the vertical glazing bars.
    move(a,(405,456,181))
    a.set_actor_rotation(u.Rotator(pitch=-27,yaw=-90,roll=0),True)
    values(c,intensity=2730.,source_width=304.,source_height=87.,temperature=2670.,
           cast_shadows=True,cast_dynamic_shadows=True,cast_volumetric_shadow=False,
           attenuation_radius=611.,specular_scale=.96,volumetric_scattering_intensity=.075,
           indirect_lighting_intensity=1.12,contact_shadow_length=.062)
    if not c.get_editor_property("cast_shadows"):
        raise RuntimeError("Window shadows")


# The editor can renumber actors during duplication. Use surveyed anchors instead.
POINTS={
    (28,492,167):dict(intensity=105.),
    (197,473,151):dict(intensity=390.,p=(215,512,174),source_radius=24.,specular_scale=.26),
    (394,472,159):dict(intensity=385.,p=(374,508,178),source_radius=26.,specular_scale=.26),
    (244,486,135):dict(intensity=255.,p=(237,513,153),source_radius=21.),
    (318,487,193):dict(intensity=130.,p=(330,512,186)),
    (487,487,193):dict(intensity=135.,p=(492,512,186)),
    (182,431,198):dict(intensity=165.,source_radius=34.,specular_scale=.22),
    (121,422,108):dict(intensity=225.,source_radius=30.,specular_scale=.17),
    (56,452,190):dict(intensity=425.,source_radius=26.,specular_scale=.20),
    (98,-497,295):dict(intensity=2210.,attenuation_radius=373.,source_radius=16.,
                       contact_shadow_length=.12,specular_scale=.81),
    (264,-393,252):dict(intensity=1580.,attenuation_radius=288.,source_radius=26.),
    (248,-353,173):dict(intensity=825.,p=(158,-350,124),attenuation_radius=240.,
                        contact_shadow_length=.115,source_radius=22.),
    (-300,-343,293):dict(intensity=4930.,contact_shadow_length=.10,volumetric_scattering_intensity=.27),
    (-580,343,282):dict(intensity=4100.,contact_shadow_length=.08,volumetric_scattering_intensity=.24),
    (970,343,344):dict(intensity=5540.,attenuation_radius=805.,source_radius=25.,
                        specular_scale=1.,contact_shadow_length=.075,volumetric_scattering_intensity=.33),
    (1112,-329,381):dict(intensity=3350.,attenuation_radius=626.,specular_scale=.96),
    (1111,336,347):dict(intensity=2950.,attenuation_radius=564.,specular_scale=.85),
    (928,58,385):dict(intensity=2690.,source_radius=112.,specular_scale=.32),
    (2200,3,452):dict(intensity=4810.,specular_scale=.28),
    (436,-390,315):dict(intensity=3400.,attenuation_radius=624.,source_radius=25.,specular_scale=.95)
}


def practical(a,settings):
    c=a.get_component_by_class(u.PointLightComponent)
    args=settings.copy()
    if "p" in args:
        move(a,args.pop("p"))
    values(c,**args)


def light():
    used=set()
    for a in ACT.get_all_level_actors():
        if isinstance(a,u.DirectionalLight):
            key(a)
        elif isinstance(a,u.SkyLight):
            values(a.get_component_by_class(u.SkyLightComponent),intensity=1.54)
        elif isinstance(a,u.RectLight):
            spill(a)
        elif isinstance(a,u.PointLight):
            p=a.get_actor_location()
            anchor=round(p.x),round(p.y),round(p.z)
            if anchor in POINTS:
                practical(a,POINTS[anchor])
                used.add(anchor)
        elif isinstance(a,u.ExponentialHeightFog):
            c=a.get_component_by_class(u.ExponentialHeightFogComponent)
            c.modify()
            u.log("DC029 inherited volumetric fog "+str(c.get_editor_property("enable_volumetric_fog")))
            c.set_fog_density(.128)
            c.set_start_distance(791.)
            c.set_fog_inscattering_color(u.LinearColor(.325,.38,.50,1))
    if used!=POINTS.keys():
        raise ValueError(f"Unmatched lights {POINTS.keys()-used}")
