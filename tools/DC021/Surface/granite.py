"""SM6 pixel expressions. World positions are in cm, tangent U runs right, V downhill."""


def scan_uv(tile_m):
    width, length = tile_m
    return f"return float2(DcWorld.y,-DcWorld.x) / float2({100*width:.8f},{100*length:.8f});"


# The model already has real mortar gaps. Fade the scan towards neutral on
# steep or very dark texels so a second grid does not cut across each course.
GRAIN = """
float luma = dot(DcColor, float3(.2126,.7152,.0722));
float keep = smoothstep(.050,.092,luma)*smoothstep(.84,.98,DcRelief.z);
float3 chip = clamp(DcColor, .028, .43);
float grit = saturate(.5 + DcGain*(DcRough-DcMedian) + .84*(.125-luma));
return float4(lerp(float3(.138,.134,.128),chip,keep), lerp(.54,grit,keep));
"""


# Infer edge faces from geometric derivatives, independent of the shading
# normal. Calling PixelNormalWS here would introduce a material dependency cycle.
FIELD = """
float3 p = DcWorld.xyz;
float2 border = min(p.xy-float2(-500,-425), float2(1000,575)-p.xy);
float inside = smoothstep(0.0,48.0,min(border.x,border.y));
float3 face = cross(ddx(p),ddy(p));
float3 up = normalize(float3(-.04,.015*sign(p.y),1));
float slope = abs(dot(face,up))*rsqrt(max(1.e-10,dot(face,face)));
float height = p.z - .04*p.x + .015*abs(p.y);
float joint = max(1.0-smoothstep(-1.35,-.28,height),1.0-smoothstep(.57,.91,slope));
float lip = smoothstep(.54,.91,slope)*(1.0-smoothstep(.94,.999,slope));
float2 q = p.xy + 6.0*sin(p.yx*float2(.061,.038)) + 2.4*sin(.119*p.xy);
float grit = DcGrain.a;
float gutter = smoothstep(204,293,abs(q.y));
float track = abs(abs(q.y-8.0*sin(.021*q.x))-86.0);
float polish = 1.0-smoothstep(5.0,32.0,track);
float band = .5 + .25*sin(dot(q,float2(.029,.059))) + .25*cos(dot(q,float2(.054,-.072)));
float2 drain = (q-float2(-115,218))/float2(195,43);
// This strip falls 15.6 cm along its length. Short low spots hold the film.
float runoff = 1.0-smoothstep(.25,1.15,dot(drain,drain));
float trapped = (1.0-smoothstep(-.30,.42,height))*(.5+.5*sin(.138*q.x+.091*q.y));
float sink = .30*DcWet + .39*band + .19*gutter + .13*polish + runoff*(.17+.47*trapped);
float fill = sink + .34*(.48-grit) - .31*height;
float film = smoothstep(.16,.76,fill)*(1.0-.82*joint);
float edge = saturate(lip*(1.0-joint) + .42*polish);
float2 boots = (p.xy-float2(-165,-47))/float2(39,37);
float contact = 1.0-smoothstep(.13,1.0,dot(boots,boots));
float dirt = saturate(.86*joint + .30*gutter*band + .39*contact);
return float4(inside,film,edge,dirt);
"""


ALBEDO = """
float3 rock = DcGrain.rgb*float3(.56,.59,.63);
float3 face = lerp(DcOld,rock,.50);
face *= lerp(1.11,.60,DcField.y) * (1.0+.29*DcField.z);
face *= lerp(float3(1,1,1),float3(.32,.256,.20),DcField.w);
return lerp(DcOld,face,DcField.x);
"""


ROUGHNESS = """
float dry = .284+.31*DcGrain.a-.102*DcField.z;
float wet = .052+.143*DcGrain.a;
float value = lerp(dry,wet,DcField.y) + .17*DcField.w;
return lerp(DcOld,clamp(.83*value+.17*DcOld,.075,.79),DcField.x);
"""


NORMAL = """
float2 chips = DcRelief.xy * smoothstep(.76,.97,DcRelief.z);
float2 detail = lerp(.75,.27,DcField.y)*chips;
float3 relief = normalize(float3(.58*DcOld.xy + detail, max(.73,DcOld.z)));
return lerp(DcOld,relief,DcField.x);
"""


# DcOld carries WatchClose's time-varying ripple and view-dependent lamp
# response. Break up broad highlights with fine grain and suppress joint glow.
LIGHT = """
float breakup = saturate(1.18-1.10*DcGrain.a + .67*(DcGrain.g-.14));
float reflectance = (.13+1.29*DcField.y)*(.43+.90*breakup);
float3 sky = float3(33,55,96)*DcField.y*(.24+.76*breakup);
float3 wet = (DcOld*reflectance + sky)*(1.0-.94*DcField.w);
return lerp(DcOld,wet,DcField.x);
"""
