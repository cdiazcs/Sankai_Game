from math import hypot, sin, cos

def norm(x,y):
    d=hypot(x,y)
    return (x/d,y/d) if d else (0.,0.)

def reflect(v,n):
    nx,ny=norm(*n); dot=v[0]*nx+v[1]*ny
    return v[0]-2*dot*nx,v[1]-2*dot*ny

def transform(points, x,y,angle=0,scale=1):
    c,s=cos(angle)*scale,sin(angle)*scale
    return [(x+c*a-s*b,y+s*a+c*b) for a,b in points]

def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))

def bezier(a,b,c,t): return lerp(lerp(a,b,t),lerp(b,c,t),t)

def clamp(x,a,b): return max(a,min(b,x))
