"""Traversal volumes, lit pools and sheltered Niagara placement for MuirWorkshop."""
import unreal as ue

ACTORS=ue.get_editor_subsystem(ue.EditorActorSubsystem)
SOLIDS=[
    ("Lane east",510,0,124,20,650,320),("Lane west",-510,0,124,20,650,320),
    ("Left kerb",0,-310,122,1010,20,300),("Right kerb",0,310,122,1010,20,300),
    ("Cart",300,164,92,390,278,215),("Freight",9,-206,62,222,140,130),
    ("Front",0,2491,154,820,18,308),("Rear left",-322,3509,148,154,18,296),
    ("Rear right",153,3509,148,496,18,296),("Stairs",-170,3662,150,160,20,300),
    ("Passage left",-255,3578,151,20,158,302),("Passage right",-85,3578,151,20,158,302),
    ("Bench",185,2551,50,250,101,100),("Father seat",126,2651,22,44,44,44),
    ("Apprentice seat",252,2655,22,44,44,44),("Drawers",159,3433,98,432,92,196),
    ("Tall clock",-321,2521,62,50,43,124),("Regulator",-35,2521,62,44,43,124)]
for s in (-1,1):
    SOLIDS.append(("Party wall",s*400,3000,164,24,1000,328))
    for i in range(3):
        SOLIDS.append(("Cabinet",s*364,2800+i*222,91,72,184,182))


def barriers():
    cube=ue.load_asset("/Engine/BasicShapes/Cube")
    for title,x,y,z,w,d,h in SOLIDS:
        actor=ACTORS.spawn_actor_from_object(cube,ue.Vector(x,y,z),ue.Rotator())
        actor.set_actor_label("Muir collision "+title)
        actor.set_actor_scale3d(ue.Vector(w/100,d/100,h/100))
        actor.set_editor_property("tags",["MuirBlock"])
        c=actor.get_component_by_class(ue.StaticMeshComponent)
        c.set_collision_profile_name("BlockAll")
        c.set_collision_enabled(ue.CollisionEnabled.QUERY_ONLY)
        c.set_cast_shadow(False)
        c.set_visibility(False)
        actor.set_actor_hidden_in_game(True)


def point(x,y,z,cd,radius,temp,source,shadow=False):
    a=ACTORS.spawn_actor_from_class(ue.PointLight,ue.Vector(x,y,z),ue.Rotator())
    a.set_actor_label("Sutherland light "+str(temp))
    c=a.get_component_by_class(ue.PointLightComponent)
    c.set_mobility(ue.ComponentMobility.MOVABLE)
    for k,value in dict(intensity_units=ue.LightUnits.CANDELAS,attenuation_radius=radius,
                        source_radius=source,cast_shadows=shadow,use_temperature=True,temperature=temp,
                        volumetric_scattering_intensity=.09,specular_scale=.58).items():
        c.set_editor_property(k,value)
    c.set_intensity(cd)


def lighting():
    point(163,2537,146,555,205,2720,8)
    point(126,2685,248,7300,485,3730,47,True)
    point(-175,2700,249,4900,425,3200,29)
    point(186,2463,199,11800,511,8900,75)
    point(85,3030,249,7400,572,5950,75)
    point(-195,3330,232,4250,480,3410,41)
    for x in (-355,355):
        point(x,2723,157,1200,279,2640,8)
        point(x,3120,207,2850,356,3120,25)
    point(166,3414,154,1560,341,2640,9)
    point(-157,3583,216,1850,251,2600,10)
    point(180,2243,287,19400,544,9680,46)
    for x in (48,323):
        point(x,2313,227,1600,295,2430,11)


def outside_rain():
    # The inherited box is 810 cm deep. Its maximum Y velocity is +42 cm/s.
    # A 485 cm setback keeps even the last particles outside the front pane.
    a=ACTORS.spawn_actor_from_class(ue.NiagaraActor,ue.Vector(158,2015,650),ue.Rotator())
    a.set_actor_label("Rain outside Sutherland")
    a.set_destroy_on_system_finish(False)
    c=a.get_component_by_class(ue.NiagaraComponent)
    system=ue.load_asset("/Game/RainCourtAssets/Rain/NS_CourtRain")
    c.set_asset(system,True)
    c.set_auto_activate(True)
    if not system or c.get_asset()!=system:
        raise RuntimeError("Missing exterior rain")
