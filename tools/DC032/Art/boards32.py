"""Individually laid pine floorboards and quiet joinery details in room centimetres."""
from random import Random
from craft import Room,PALETTE,COLOURS

TONES=("PineHeart","PineSap","PineKnot","PineWax")
for name,color in zip(TONES,((.24,.146,.086),(.28,.183,.118),(.2,.129,.079),(.23,.143,.085))):
    COLOURS[name]=color
PALETTE.update(COLOURS)
COLOURS.update(BoardGap=(.036,.025,.018),BlackNail=(.054,.049,.043))
PALETTE.update(COLOURS)


def floors():
    rng=Random(471032)
    q=Room()
    q.box("BoardGap",0,500,-4.,819.9,1000,1.1,.08)
    x=-410.
    runs=[]
    while x<410-.01:
        width=min(rng.uniform(17.,25.),410-x)
        if 410.-x-width<9.:
            width=410.-x
        seam=100+rng.uniform(-22,70)
        ends=[0.,seam]
        while ends[-1]<760.:
            ends.append(ends[-1]+rng.uniform(169.,276.))
        if ends[-1]>929.:
            ends.pop()
        ends.append(1000.)
        for a,b in zip(ends,ends[1:]):
            key=rng.choices(TONES,weights=(4,2,2,1))[0]
            # Flush at both thresholds. The underlay remains below the bevels.
            inset=.063 if a else .012
            end=.064 if b<1000. else .010
            q.box(key,x+width/2,(a+inset+b-end)/2,-1.62,width-.135,b-a-inset-end,3.24,.083)
            runs.append((x,x+width,a,b,key))
            if a>0.:
                for t in (.23,.76):
                    q.disc("BlackNail",x+width*t,a+2.23,-.025,.147,.025,n=8)
        x+=width
    if len(runs)<160:
        raise ValueError(f"Unexpected board count {len(runs)}")
    return q,runs
