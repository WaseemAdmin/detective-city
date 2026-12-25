"""Author bounded head and ear gestures on exact rest geometry."""
from math import radians
import bpy
import numpy as np

PIVOTS={
    "Horse":{"PinnaLeft":(2.506,2.994,2.117),"PinnaRight":(2.657,3.012,2.128)},
    "Residents":{"ReaderHead":(4.067,3.351,1.53),"ClerkHead":(-1.48,6.51,1.67),
                 "CourierHead":(-1.171,7.004,1.635)},
}
# Time is seconds. The returning still intervals prevent repeated twitching.
KEYS={
    "Horse":{
        "PinnaLeft":[(1.05,0),(1.33,-16),(1.69,-8),(1.98,0),(4.65,0),(4.87,9),(5.15,0)],
        "PinnaRight":[(2.92,0),(3.34,13),(3.53,7),(3.92,0)],
    },
    "Residents":{
        "ReaderHead":[(1.5,0),(2.62,-9),(4.1,-7),(5.05,0),(10.1,0),(11.03,5),(12.71,0)],
        "ClerkHead":[(.8,0),(1.7,-8),(3.05,-6),(4.15,0),(7.7,0),(8.45,7),(9.3,1),(9.95,0)],
        "CourierHead":[(4.1,0),(5.65,8),(6.21,6),(7.48,0),(11.47,0),(12.18,-5),(13.1,0)],
    },
}
LOOP={"Horse":8.,"Residents":14.}

def ramp(v,a,b):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)

def blend(role,material,p):
    y,x,z=p.T
    result={}
    if role=="Horse" and material=="Keep_Clyde":
        # The narrow ear tips sit beyond the brow and bridled poll. Leave the
        # mane, forehead and all contact geometry at their imported transform.
        transverse=.258819*(x-3.95)+.965926*(y-2.34)
        base=ramp(z,2.145,2.233)*(1-ramp(x,3.07,3.14))
        left=base*ramp(-transverse,.035,.075)
        right=base*ramp(transverse,.026,.067)
        result={"PinnaLeft":left,"PinnaRight":right}
    elif role=="Residents" and material in ("Keep_Neighbours","Keep_Tailored"):
        # Region bounds include neck and hat, with shoulders and the
        # shared document staying on Root throughout the loop.
        for n,(cy,cx,cz) in PIVOTS[role].items():
            mask=(abs(x-cx)<.27)&(abs(y-cy)<.28)
            result[n]=mask*ramp(z,cz,cz+.065)
    else:
        result={n:np.zeros(len(p)) for n in PIVOTS[role]}
    return result

def rig(role):
    data=bpy.data.armatures.new(role+"Rig")
    obj=bpy.data.objects.new(role+"Rig",data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    root=data.edit_bones.new("Root")
    root.head=(0,0,0)
    root.tail=(0,0,.2)
    for n,pivot in PIVOTS[role].items():
        bone=data.edit_bones.new(n)
        bone.head=pivot
        bone.tail=(pivot[0],pivot[1],pivot[2]+.135)
        bone.parent=root
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj

def animate(arm,role):
    scene=bpy.context.scene
    scene.render.fps=30
    scene.frame_start=1
    scene.frame_end=round(LOOP[role]*30)+1
    for label,keys in KEYS[role].items():
        bone=arm.pose.bones[label]
        bone.rotation_mode="XYZ"
        channel=0 if role=="Horse" or label=="ReaderHead" else 1
        for time,angle in [(0,0),*keys,(LOOP[role],0)]:
            p=[0.,0.,0.]
            p[channel]=radians(angle)
            bone.rotation_euler=p
            bone.keyframe_insert(data_path="rotation_euler",frame=round(time*30)+1)
    arm.animation_data.action.name=role+"Idle"
    scene.frame_set(1)
