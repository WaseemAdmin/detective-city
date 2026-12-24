"""Light the stepped close and open the old blind intersection for the extended lane."""
from pathlib import Path
import runpy
import unreal as ue
from private_stage import TOOLS
from layout import ACTORS,point
from surveys import DEST, LIB, save


def rain(actor):
    component=actor.get_component_by_class(ue.NiagaraComponent)
    source=component.get_asset()
    if source.get_name()!="NS_CourtRain":
        raise RuntimeError("RainCourt source missing")
    system=LIB.duplicate_asset("/Game/RainCourtAssets/Rain/NS_CourtRain",DEST+"/NS_DuskRain")
    material=ue.load_asset("/Game/RainCourtAssets/Rain/M_RainStreak")
    configure=runpy.run_path(str(TOOLS/"DC022/Rain/emitter.py"))["configure"]
    # A shorter box excludes the projecting book awning and stops below the bridge.
    configure.__globals__.update(RATE=1350.,BOX=(1400.,730.,35.),SPRITE=((.92,12.),(1.7,22.)))
    bounds,report=configure(system,material)
    system.set_editor_property("FixedBounds",bounds)
    save(system)
    component.set_asset(system,True)
    component.set_system_fixed_bounds(bounds)
    if component.get_asset()!=system or not component.is_visible():
        raise ValueError("Invisible rain")
    report.update(system=system.get_path_name(),active=component.get_editor_property("auto_activate"))
    return report


def weather():
    distant=[]
    books=0
    rain_report=None
    for actor in ACTORS.get_all_level_actors():
        x,y,z=tuple(getattr(actor.get_actor_location(),k) for k in "xyz")
        label=actor.get_actor_label()
        if label=="RainCourt falling rain":
            rain_report=rain(actor)
        elif label.startswith("Innes Second Hand"):
            actor.set_actor_location(ue.Vector(-342,0,-13.68),False,True)
            books+=1
        elif isinstance(actor,ue.StaticMeshActor):
            # Preserve the sloping road slabs and the side-wall runs nearest the vault.
            tower=6190<x<6620 and abs(y+638)<259 and z>820
            end=label.startswith("UpperClose_") and x>4130 and z>.04*x+12
            if tower or end:
                distant.append(actor)
        elif isinstance(actor,ue.ExponentialHeightFog):
            fog=actor.get_component_by_class(ue.ExponentialHeightFogComponent)
            fog.set_fog_density(.145)
            fog.set_fog_height_falloff(.39)
            fog.set_second_fog_density(.055)
            fog.set_start_distance(340.)
            fog.set_volumetric_fog(True)
            fog.set_volumetric_fog_extinction_scale(1.08)
            fog.set_fog_inscattering_color(ue.LinearColor(.24,.275,.427,1))
        elif isinstance(actor,ue.PointLight):
            lamp=actor.get_component_by_class(ue.PointLightComponent)
            if 176<x<625 and 505<y<530 and 180<z<264:
                lamp.set_intensity(lamp.get_editor_property("intensity")*.65)
            if 5750<x<5900 and abs(y+235)<20:
                actor.set_actor_location(ue.Vector(5480,701,2320),False,True)
    if not rain_report or len(distant)<100 or books!=1:
        raise RuntimeError(f"Incorrect scene {books} {len(distant)} {rain_report}")
    ACTORS.destroy_actors(distant)
    for x,y,z,cd,radius,temp,r in [
        (403,-370,299,2350,289,2430,13),(248,-353,173,780,211,2740,21),
        (722,-391,367,1100,330,2760,21),(56,452,190,945,257,2860,26),
        (121,422,108,680,255,2620,23),(394,472,159,510,232,2640,25),
        (1380,-112,290,2450,475,4780,37)]:
        point(x,y,z,cd,radius,temp,r)
    for x,y in ((1770,-355),(2300,327),(3200,-327),(4300,336),(5600,-295),(6700,496)):
        point(x,y,x*.04+329,3980,530,2530,17)
    return dict(removed=len(distant),rain=rain_report)
