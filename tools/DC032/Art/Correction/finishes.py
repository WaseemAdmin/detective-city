"""Adjust only the visible floor and interior plaster. Reuse the audited PBR scans."""
import unreal as u
from common import ASSETS
from finish32 import EDIT, P, STONE, WOOD, Finish, Graph, load_maps


class CorrectedFinish(Finish):
    def __init__(self, name):
        tools = u.AssetToolsHelpers.get_asset_tools()
        mat = tools.create_asset(name, ASSETS + "/Material", u.Material, u.MaterialFactoryNew())
        if not mat:
            raise RuntimeError(f"Could not create {name}")
        Graph.__init__(self, u, mat)


def floor():
    g = CorrectedFinish("WornPine")
    uv = g._node("TextureCoordinate", -2180, -590), ""
    grain = g._shader("Two metre grain, rotated to board axis",
                      "return float2(-UV.y, UV.x)*.5;", 2, -1880, -590, UV=uv)
    other = g._shader("Second intact grain strip", "return Grain+float2(.05556,.18);",
                      2, -1570, -250, Grain=grain)
    blend = g._shader("Suppress joints within the individual wooden boards",
                      "return 1.-smoothstep(.103,.201,abs(frac(9.*Grain.x-.02)-.5));",
                      1, -1270, -920, Grain=grain)
    a = load_maps(g, grain, WOOD, "wood")
    b = load_maps(g, other, WOOD, "wood")
    g.layer(P.MP_BASE_COLOR, "Oiled pine, natural scan contrast", """
float3 wood=lerp(A,B,Gap);
return min(float3(.71,.61,.49),wood*float3(1.19,1.05,.82)+float3(.014,.009,.006));
""", 3, -590, A=a["diff"], B=b["diff"], Gap=blend)
    g.layer(P.MP_ROUGHNESS, "Dull wear", "return .22+.46*lerp(A.r,B.r,Gap);",
            1, -230, A=a["rough"], B=b["rough"], Gap=blend)
    g.layer(P.MP_NORMAL, "Longitudinal relief",
            "float3 n=lerp(A,B,Gap); return normalize(float3(.67*n.y,-.67*n.x,max(.43,n.z)));",
            3, 120, A=a["nor_dx"], B=b["nor_dx"], Gap=blend)
    g.wire(P.MP_SPECULAR, (g._node("Constant", -800, 360, r=.34), ""))
    return g.finish()


def limewash():
    g = CorrectedFinish("QuietLimewash")
    p = g._node("WorldPosition", -1940, -650), ""
    vertex = g._node("VertexNormalWS", -2180, -330)
    normal = g._node("VertexInterpolator", -1920, -330)
    g._wire((vertex, ""), normal, "")
    uv = g._shader("Original masonry scale, 250 cm",
                   "return float2(abs(Axis.x)>.52 ? Pos.y : -Pos.x,-Pos.z)/250.;",
                   2, -1610, -490, Pos=p, Axis=(normal, ""))
    maps = load_maps(g, uv, STONE, "stone")
    interior = g._shader("Begin the revised finish inside the threshold",
                         "return smoothstep(530.,550.,Pos.y);", 1, -880, 230, Pos=p)
    # Retain exactly the v1 wall response at the outer threshold and street.
    original_wear = g._shader("Inherited wall mask outside the workshop", """
float n=.49+.17*sin(.023*W.y+.035*W.x)+.11*sin(.129*W.z+.056*W.y)+.08*cos(.19*W.x+.041*W.z);
return smoothstep(.605,.835,n+.17*(1.-smoothstep(130.,167.,W.z)));
""", 1, -870, 440, W=p)
    g.layer(P.MP_BASE_COLOR, "Lime with even mineral variation", """
float shade=.93+.053*sin(W.y*.055+W.z*.037)+.033*sin(W.x*.093)*cos(W.z*.153);
float3 outside=lerp(float3(.43,.429,.373)*shade,Stone*float3(.63,.60,.532),.92*Wear);
float grain=smoothstep(.04,.40,dot(Stone,float3(.21,.72,.07)));
float faint=lerp(.93,1.06,grain);
float3 plaster=float3(.35,.326,.282)*faint;
return lerp(outside,plaster,Interior);
""", 3, -590, W=p, Stone=maps["diff"], Wear=original_wear, Interior=interior)
    g.layer(P.MP_NORMAL, "Subtle mineral relief inside",
            "return normalize(float3(N.xy*lerp(.14+.62*Wear,.17,Interior),max(N.z,.54)));",
            3, -190, N=maps["nor_dx"], Wear=original_wear, Interior=interior)
    g.layer(P.MP_ROUGHNESS, "Dry plaster",
            "return lerp(lerp(.84,R.r,.68*Wear),.80+.08*R.r,Interior);",
            1, 150, R=maps["rough"], Wear=original_wear, Interior=interior)
    return g.finish()
