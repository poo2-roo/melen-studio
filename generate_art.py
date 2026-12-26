import random, math, pathlib
out=pathlib.Path("frontend/public/art")
themes={
"ember":("#291a39","#ed8e69","#ffd49b","#613e57","#312b47","#151c31"),
"verdant":("#153f46","#91bf9a","#e6d9a5","#426d62","#254c48","#142d32"),
"orbit":("#10142e","#59468b","#eaa0b4","#393d70","#252b50","#111b35"),
"frost":("#244966","#9ac6dc","#f2e9dc","#527c98","#31526c","#1b334c"),
"dune":("#513237","#d79058","#ffdb91","#9c5941","#663b37","#392a32"),
"moss":("#1e3940","#769980","#d4d0a0","#45645c","#294945","#182e34"),
}
def draw(name,colors):
 r=random.Random(name); a,b,c,mid,near,front=colors
 s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 500" preserveAspectRatio="xMidYMid slice"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{a}"/><stop offset=".63" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient><radialGradient id="glow"><stop stop-color="{c}" stop-opacity=".8"/><stop offset="1" stop-color="{b}" stop-opacity="0"/></radialGradient><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".65" numOctaves="3" stitchTiles="stitch"/></filter></defs><rect width="1200" height="500" fill="url(#sky)"/><ellipse cx="835" cy="167" rx="330" ry="190" fill="url(#glow)"/><circle cx="838" cy="150" r="66" fill="{c}" opacity=".88"/>']
 for i in range(75):
  x=r.randrange(1200); y=r.randrange(12,180); s.append(f'<circle cx="{x}" cy="{y}" r="{r.choice([.6,1,1.3])}" fill="{c}" opacity=".6"/>')
 for i in range(14):
  y=r.randrange(65,210); x=r.randrange(1200); s.append(f'<path d="M{x} {y} q70 -5 150 0 t160 -1" fill="none" stroke="{c}" stroke-width="{r.randrange(1,4)}" opacity=".18"/>')
 for layer,(base,col,amp) in enumerate([(240,mid,80),(290,mid,80),(335,near,72),(390,near,62),(458,front,50)]):
  pts=[(0,base)]
  for x in range(30,1230,30):
   y=base-amp*(.5+.35*math.sin(x/83+layer*2)+.23*math.sin(x/41+layer)+r.uniform(-.16,.16))
   pts.append((x,y))
  points=' '.join(f'{x},{y:.1f}' for x,y in pts)
  s.append(f'<polygon points="{points} 1230,500 0,500" fill="{col}" opacity="{.72 if layer==0 else 1}"/>')
  for j in range(1,len(pts)-1):
   x,y=pts[j]; xx,yy=pts[j+1]
   if y<pts[j-1][1] and y<yy:
    s.append(f'<path d="M{x} {y:.1f} L{xx} {yy:.1f} L{x+42} {base+28} Z" fill="{c}" opacity="{.12 if layer<3 else .06}"/>')
  if layer in [2,3,4]:
   for j in range(150):
    x=r.randrange(1200); idx=min(x//30,len(pts)-1); y=pts[idx][1]+r.uniform(1,17); h=r.uniform(5,22)*(layer/3)
    s.append(f'<path d="M{x} {y-h:.1f} l{-h*.3:.1f} {h:.1f} h{h*.6:.1f} Z" fill="{front if layer>2 else near}" opacity=".85"/>')
 s.append('<rect width="1200" height="500" filter="url(#grain)" opacity=".095" style="mix-blend-mode:soft-light"/></svg>')
 (out/f'{name}.svg').write_text(''.join(s),encoding='utf-8')
for n,c in themes.items(): draw(n,c)
