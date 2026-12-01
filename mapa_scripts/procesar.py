import json,sys,math,heapq,collections
src,out=sys.argv[1],sys.argv[2]
d=json.load(open(src))
LAT0,LON0=-19.045,-65.26
KX=math.cos(math.radians(LAT0))*111320; KY=110574
def xy(lat,lon): return ((lon-LON0)*KX,(LAT0-lat)*KY)
def dist(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
P={ # puntos clave (OSM)
 'plaza':(-19.04755,-65.25955),
 'departamental':(-19.03967,-65.24679),
 'interprovincial':(-19.0368,-65.24299),
 'nueva':(-19.07849,-65.25709),
 'churuquella':(-19.06378,-65.24812),
 'sicasica':(-19.05636,-65.24376),
 'tarabuco_parada':(-19.04938,-65.24601),
 'potolo1':(-19.02918,-65.26256),
 'potolo2':(-19.03055,-65.25578),
 'lajastambo':(-19.0126,-65.3087),
 'azari':(-19.0826,-65.23675),
 'aeropuerto_jza':(-19.01005,-65.2906),
 'mercado_central':(-19.04519,-65.25897),
}
# ---- grafo vial (no dirigido, aproximación) ----
G=collections.defaultdict(list); coord={}
for e in d['elements']:
    t=e.get('tags',{})
    if e['type']!='way' or 'highway' not in t or 'geometry' not in e: continue
    g=e['geometry']; ns=[(round(p['lat'],7),round(p['lon'],7)) for p in g]
    for n,p in zip(ns,g):
        coord[n]=xy(p['lat'],p['lon'])
    for a,b in zip(ns,ns[1:]):
        w=dist(coord[a],coord[b]); G[a].append((b,w)); G[b].append((a,w))
def nearest(pt):
    q=xy(*pt); return min(coord,key=lambda n:dist(coord[n],q))
PRED={}
def dijkstra(s):
    D={s:0};h=[(0,s)];pr={};PRED[s]=pr
    while h:
        dd,u=heapq.heappop(h)
        if dd>D[u]:continue
        for v,w in G[u]:
            nd=dd+w
            if nd<D.get(v,1e18): D[v]=nd; pr[v]=u; heapq.heappush(h,(nd,v))
    return D
near={k:nearest(v) for k,v in P.items()}
res={}
for o in ['plaza','departamental','interprovincial','nueva','lajastambo','azari','aeropuerto_jza']:
    D=dijkstra(near[o])
    for t in ['plaza','departamental','interprovincial','nueva','lajastambo','azari']:
        if t==o: continue
        res[f'{o}->{t}']={'via_km':round(D.get(near[t],float('nan'))/1000,2),'recta_km':round(dist(xy(*P[o]),xy(*P[t]))/1000,2),'snap_m':round(dist(coord[near[t]],xy(*P[t])))}
for k,v in res.items(): print(k,v)
# ---- proxy: km de calles residenciales por radio ----
segs=[]
for e in d['elements']:
    t=e.get('tags',{})
    if t.get('highway') in ('residential','living_street','unclassified') and 'geometry' in e:
        g=[xy(p['lat'],p['lon']) for p in e['geometry']]
        for a,b in zip(g,g[1:]): segs.append(((a[0]+b[0])/2,(a[1]+b[1])/2,dist(a,b)))
tot=sum(s[2] for s in segs)
cx=sum(s[0]*s[2] for s in segs)/tot; cy=sum(s[1]*s[2] for s in segs)/tot
clat=LAT0-cy/KY; clon=LON0+cx/KX
print('km calles locales total',round(tot/1000,1),'centroide',round(clat,5),round(clon,5))
prox={}
for k in ['departamental','interprovincial','nueva','plaza']:
    c=xy(*P[k]); row={}
    for r in (1000,2000,3000):
        row[r]=round(100*sum(s[2] for s in segs if math.hypot(s[0]-c[0],s[1]-c[1])<=r)/tot,1)
    prox[k]=row; print('proxy % calles locales dentro de radio',k,row)
print('centroide->', {k:round(dist((cx,cy),xy(*v))/1000,2) for k,v in P.items() if k in('plaza','departamental','interprovincial','nueva')})
# ---- capas simplificadas para el mapa ----
def dp(pts,eps):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1e-9
    i_max,dm=0,0
    for i in range(1,len(pts)-1):
        p=pts[i]; dd=abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/L
        if dd>dm: i_max,dm=i,dd
    if dm>eps: return dp(pts[:i_max+1],eps)[:-1]+dp(pts[i_max:],eps)
    return [a,b]
layers=collections.defaultdict(list)
cls={'residential':'loc','living_street':'loc','unclassified':'loc','tertiary':'ter','secondary':'sec','primary':'pri','primary_link':'pri','trunk':'tru','trunk_link':'tru','motorway':'tru'}
for e in d['elements']:
    t=e.get('tags',{})
    if 'geometry' not in e: continue
    if 'highway' in t: c=cls.get(t['highway'])
    elif t.get('waterway')=='river': c='rio'
    elif t.get('waterway')=='stream': c='que'
    elif t.get('aeroway')=='aerodrome': c='aer'
    else: continue
    if not c: continue
    g=[xy(p['lat'],p['lon']) for p in e['geometry']]
    g=dp(g,7 if c=='loc' else 5)
    layers[c].append([v for p in g for v in (round(p[0]),round(p[1]))])
def camino(o,t):
    pr=PRED[near[o]]; n=near[t]; out=[]
    while n in pr or n==near[o]:
        out.append(coord[n])
        if n==near[o]: break
        n=pr[n]
    g=dp(out[::-1],4); return [v for p in g for v in (round(p[0]),round(p[1]))]
caminos={'plaza-departamental':camino('plaza','departamental'),'plaza-nueva':camino('plaza','nueva'),'departamental-nueva':camino('departamental','nueva'),'departamental-interprovincial':camino('departamental','interprovincial')}
# salidas: punto de cada troncal más lejano a la plaza dentro de la vista
VIEW=(-6600,-5200,4600,5600); pl=xy(*P['plaza'])
salidas={}
for e in d['elements']:
    t=e.get('tags',{})
    nm=t.get('name') or ''
    if t.get('highway')=='trunk' and nm.startswith('RN') or nm=='Doble Vía Sucre-Yamparáez':
        for q in e['geometry']:
            c=xy(q['lat'],q['lon'])
            if VIEW[0]<=c[0]<=VIEW[2] and VIEW[1]<=c[1]<=VIEW[3]:
                if dist(c,pl)>salidas.get(nm,(0,None))[0]: salidas[nm]=(dist(c,pl),[round(c[0]),round(c[1])])
print({k:v[1] for k,v in salidas.items()})
pts={k:[round(v) for v in xy(*p)] for k,p in P.items()}
pts['centroide']=[round(cx),round(cy)]
xs=[v for L in layers.values() for l in L for v in l[0::2]]; ys=[v for L in layers.values() for l in L for v in l[1::2]]
json.dump({'bbox':[min(xs),min(ys),max(xs),max(ys)],'layers':layers,'pts':pts,'rutas':res,'proxy':prox,'caminos':caminos,'salidas':{k:v[1] for k,v in salidas.items()}},open(out,'w'),separators=(',',':'))
print({k:len(v) for k,v in layers.items()})
