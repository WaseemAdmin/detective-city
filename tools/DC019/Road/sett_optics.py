"""Pixel expressions for the existing granite courses. Distances are world cm."""


# The original mesh UVs select the interior of a particular scanned stone.
# Keep those coordinates intact. Use a second, rotated sample of the ARM scan
# for broad variations in drainage, without stamping its seams into the albedo.
WEAR_UV = """
float2 p = DcWorld.xy;
float2 q = float2(.8*p.x + .6*p.y, .8*p.y - .6*p.x);
return q / 313.0 + .019 * sin(q.yx * .021);
"""


def _basins():
    # Elongated depressions on the approach, following the two gutter channels
    # and worn lines of travel. Their edges are distorted in the common field.
    for x, y, a, b in ((-838, 212, 109, 49), (-710, 240, 114, 38),
                       (-450, 188, 143, 49), (-785, -103, 134, 43),
                       (-573, -34, 96, 38), (-150, -66, 128, 45)):
        yield f"pool = max(pool, 1.0 - length((q - float2({x},{y})) / float2({a},{b})));"


def _impacts():
    # Two independent sets of impact times. Keep each growing annulus inside
    # its cell, and fade its last few centimetres before resetting the phase.
    for size, x, y, rate in ((79, 14, 33, .91), (63, 48, -11, 1.22)):
        yield f"""
{{
    float2 g = (p + float2({x},{y})) / {size}.0;
    float2 cell = floor(g);
    float3 h = frac(float3(cell.xyx) * float3(.1031,.11369,.13787));
    h += dot(h, h.yzx + 33.33);
    h = frac((h.xxy + h.yzz) * h.zyx);
    float2 delta = (frac(g) - (.30 + .40 * h.xy)) * {size}.0;
    float dist = length(delta);
    float age = frac(DcClock * ({rate} + .32 * h.x) + h.z);
    float radius = {size}.0 * (.023 + .215 * age);
    float front = dist - radius;
    float width = 1.30 + footprint;
    float crest = saturate(1.0 - abs(front) / width);
    float trough = saturate(1.0 - abs(front + 2.45) / width);
    float second = saturate(1.0 - abs(front + 5.0) / width);
    float life = smoothstep(.0,.08,age) * (1.0 - smoothstep(.62,1.0,age));
    float wave = (crest - .70*trough + .44*second) * life;
    slope += delta / max(dist,.5) * wave;
    glint += wave;
}}
"""


FILM = """
float2 p = DcWorld.xy;
float2 q = p + float2(12,7) * sin(p.yx * float2(.063,.036))
             + float2(6,4) * sin(float2(.107,.129)*p + .3);
float pool = 0;
""" + "\n".join(_basins()) + """
float gutter = smoothstep(166,275,abs(p.y));
float low = .23*sin(.022*q.x + .046*q.y) + .13*cos(.073*q.x - .035*q.y)
          + .09*sin(.17*q.y - .081*q.x);
float wear = (.55 - DcWear.g)*.42 + (.55 - DcStone.g)*.23;
float catchment = max(.035 + .23*gutter + low, pool + .24*low);
float water = smoothstep(.12,.48,catchment + wear + .14*DcWet);
float openSky = 1.0 - smoothstep(1100,1170,p.x) * (1.0 - smoothstep(1510,1580,p.x));
water *= lerp(.28,1.0,openSky);
float footprint = min(1.85,.33 * length(fwidth(p)));
float2 slope = 0;
float glint = 0;
""" + "\n".join(_impacts()) + """
float visibility = openSky * water * (1.0 - smoothstep(1050,2050,DcDepth));
return float4(water, slope * visibility, clamp(glint,-.8,1.0)*visibility);
"""


STONE = """
float damp = saturate(.12 + .48*DcWet + .64*DcFilm.x);
float variation = clamp(1.12 - .25*DcWear.g + .13*(DcWear.r-.7), .78,1.21);
return DcAlbedo * DcTint * variation * lerp(1.0,.62,damp);
"""

ROUGHNESS = """
float grain = saturate(.72*DcStone.g + .28*DcWear.g);
float stone = .183 + .39*grain - .14*DcWet;
return clamp(lerp(stone,.068+.097*grain,DcFilm.x) + .024*abs(DcFilm.w),.073,.61);
"""

NORMAL = """
// Course UVs run along +Y and -X. Water fills fine relief, not the bevels.
float2 drift = float2(DcFilm.z, -DcFilm.y);
float2 grain = DcNormal.xy * lerp(1.06,.22,DcFilm.x);
return normalize(float3(grain + .081 * drift, max(.65,DcNormal.z)));
"""


def reflected_light(lamps):
    """Analytic, view-dependent highlights supplement the physical specular response."""
    lights = []
    for x, y, z, power in lamps:
        lights.append(f"""
{{
    float3 toLamp = float3({x},{y},{z}) - DcWorld;
    float d2 = dot(toLamp,toLamp);
    float3 l = toLamp * rsqrt(max(d2,1.0));
    float side = abs(l.x * ray.y - l.y * ray.x);
    float miss = abs(l.z - ray.z);
    float aligned = smoothstep(.40,.81,dot(l,ray));
    float trace = 1.0 - smoothstep(.008,.083,side);
    float halo = 1.0 - smoothstep(.023,.203,side);
    float falloff = 1.0 / (1.0 + d2 / 1680000.0);
    amber += {power} * aligned * falloff * (trace*trace + .20*halo)
             * (1.0 - smoothstep(.06,.41,miss));
}}
""")
    return """
float3 up = normalize(float3(-.04,.015*sign(DcWorld.y),1));
float3 normal = normalize(lerp(DcSurface,up,.45 + .37*DcFilm.x)
                + float3(.074*DcFilm.yz,0));
float3 ray = reflect(-normalize(DcView),normal);
float amber = 0;
""" + "\n".join(lights) + """
float crown = smoothstep(.82,.995,dot(DcSurface,up));
float skyView = 1.0 - smoothstep(.16,.76,abs(ray.y));
float grazing = 1.0 - saturate(dot(normal,DcView));
float uncovered = 1.0 - smoothstep(1090,1180,DcWorld.x)
                   * (1.0 - smoothstep(1500,1600,DcWorld.x));
float film = DcFilm.x;
float fleck = saturate(.98 - .90*DcStone.g + .28*(DcWear.r-.45));
float mirror = (.10 + .42*DcWet + .89*film) * (.25 + fleck);
float sky = (.23 + .77*skyView) * (.13 + .87*uncovered)
          * (.35 + .65*grazing) * (1.0 + .24*ray.x);
float3 cool = float3(59,96,151) * sky;
float3 lamp = float3(880,395,102) * min(1.12,amber);
float3 ripple = float3(105,147,193) * DcFilm.w * (.56 + .44*grazing);
return max(0.0, crown * (mirror*(cool+lamp) + ripple));
"""
