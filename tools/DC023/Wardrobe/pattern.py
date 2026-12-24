"""Original pattern drafting conventions. Lengths in cm, right X, rear Y, up Z."""
from dataclasses import dataclass, fields
from math import cos, isfinite, pi, sin, sqrt


@dataclass(frozen=True)
class Measures:
    height: float
    chest: float
    waist: float
    hip: float
    shoulder: float
    neck: float
    sleeve: float
    inseam: float
    head: float
    foot: float

    @classmethod
    def take(cls, values):
        if values.get("units") != "cm":
            raise ValueError("Confirm centimetres before drafting")
        dims = [values[f.name] for f in fields(cls)]
        if any(type(n) not in (int,float) or not isfinite(n) or n<=0 for n in dims):
            raise ValueError("Expected finite positive measurements")
        m = cls(*dims)
        if not (m.foot<m.shoulder<m.chest and m.inseam<m.belt<m.nape<m.height):
            raise ValueError("Inconsistent lengths or girths")
        return m

    # Construction lines are adjustable pattern rules, never measured landmarks.
    @property
    def belt(self):
        return self.inseam+.145*self.height

    @property
    def nape(self):
        return .852*self.height

    @property
    def hem(self):
        return .51*self.inseam

    @property
    def hatline(self):
        return self.height-.142*self.head


def radii(girth,ratio):
    """Horizontal semiaxes by Ramanujan's ellipse perimeter approximation."""
    w = girth/(pi*(3*(1+ratio)-sqrt((3+ratio)*(1+3*ratio))))
    return w,w*ratio


def interpolate(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            t = max(0,(z-a[0])/(b[0]-a[0]))
            return tuple(x+t*(y-x) for x,y in zip(a[1:],b[1:]))
    return rows[-1][1:]


def rings(profile,count=48):
    return [[(x+w*sin(a),y+d*cos(a),z) for a in angles(count)] for z,x,y,w,d in profile]


def angles(n):
    return [2*pi*i/n for i in range(n)]


def span(n):
    return [i/n for i in range(n+1)]
