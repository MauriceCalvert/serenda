"""HARDENED validation: robust null + 3rd composer + order-shuffle test.

The order-shuffle test is the decisive one for the operator's principle (order-
in-time): scramble the (pitch,duration) values within each voice while KEEPING
the metric grid (offsets/bars), recompute the gesture features, and see whether
the Bach-vs-Telemann separation collapses. If it does, the discrimination rides
on gesture SEQUENCE/contour, not order-free note frequencies.
"""
import sqlite3, random, math
from collections import defaultdict, Counter
from statistics import mean, pstdev

random.seed(1729)
DB=r"D:\projects\Barok\barok\db\all.db"
con=sqlite3.connect(DB); cur=con.cursor()
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,
    'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10}
TONAL=['ascent','descent','turn','neighbour','leap','repeat']
RHY=['run','sustain','dotted','syncope','plain','other']
FEAT=( ['mT_'+v for v in TONAL]+['bT_'+v for v in TONAL]
     + ['mR_'+v for v in RHY]+['bR_'+v for v in RHY]+['mSeq','bSeq','sync','gap','mb'] )

def two_track(cid):
    return [r[0] for r in cur.execute(
        "SELECT p.ID FROM tPiece p JOIN tTrack t ON t.piece=p.ID WHERE p.composer=? GROUP BY p.ID HAVING COUNT(t.ID)=2",(cid,))]
def key_of(pid):
    r=cur.execute("SELECT value FROM tMeta WHERE piece=? AND type='keypitch'",(pid,)).fetchone()
    return PC.get(r[0]) if r and r[0] in PC else None
def load_line(tid,top):
    rows=cur.execute("SELECT Offset,Duration,midiNote,bar,beat FROM tNote WHERE track=? ORDER BY Offset,midiNote",(tid,)).fetchall()
    byon=defaultdict(list)
    for off,dur,m,bar,beat in rows: byon[round(off,4)].append((m,dur,bar,beat))
    ons=sorted(byon); pick=(lambda L:max(L)) if top else (lambda L:min(L))
    return [(o,)+pick(byon[o]) for o in ons]

def shuffle_line(line):
    """keep time slots (off,bar,beat); scramble the (midi,dur) values."""
    slots=[(o,bar,beat) for o,m,dur,bar,beat in line]
    vals=[(m,dur) for o,m,dur,bar,beat in line]
    random.shuffle(vals)
    return [(slots[i][0],vals[i][0],vals[i][1],slots[i][1],slots[i][2]) for i in range(len(line))]

def tonal_hist(line,tonic):
    degs=[m-tonic for _,m,_,_,_ in line]; v=Counter()
    for i in range(len(degs)-3):
        w=degs[i:i+4]; iv=[w[k+1]-w[k] for k in range(3)]; net=w[3]-w[0]
        if any(abs(x)>=3 for x in iv): v['leap']+=1
        elif sum(1 for x in iv if x==0)>=2: v['repeat']+=1
        elif all(x>0 for x in iv) or (net>=2 and all(x>=0 for x in iv)): v['ascent']+=1
        elif all(x<0 for x in iv) or (net<=-2 and all(x<=0 for x in iv)): v['descent']+=1
        elif abs(net)<=1: v['neighbour']+=1
        else: v['turn']+=1
    t=sum(v.values()) or 1; return [v[k]/t for k in TONAL]
def seq_frac(line):
    p=[m for _,m,_,_,_ in line]; iv=[b-a for a,b in zip(p,p[1:])]; cov=0
    for L in (3,2):
        for i in range(len(iv)-2*L+1):
            if iv[i:i+L]==iv[i+L:i+2*L] and iv[i:i+L]!=[0]*L: cov+=1
    return cov/(len(iv) or 1)
def rhythm_hist(line):
    v=Counter()
    for k,(off,m,dur,bar,beat) in enumerate(line):
        d=round(dur/0.0625); nxt=line[k+1][2] if k+1<len(line) else None
        phase=(beat-round(beat)) if beat is not None else 0.0
        if d in (3,6,12,24) or (nxt and abs(dur-3*nxt)<1e-6): v['dotted']+=1
        elif abs(phase)>0.01 and d>=4: v['syncope']+=1
        elif d>=8: v['sustain']+=1
        elif d<=2: v['run']+=1
        elif d==4: v['plain']+=1
        else: v['other']+=1
    t=sum(v.values()) or 1; return [v[k]/t for k in RHY]
def coord(mel,bas):
    ma=sorted(set(round(o,4) for o,_,_,_,_ in mel)); ba=sorted(set(round(o,4) for o,_,_,_,_ in bas))
    sync=len(set(ma)&set(ba))/len(ma) if ma else 0
    mt={round(o,4):m for o,m,_,_,_ in mel}; bb={round(o,4):m for o,m,_,_,_ in bas}
    g=[mt[o]-bb[o] for o in set(mt)&set(bb)]; gap=mean(g)/12 if g else 0
    return [sync,gap,min(len(ma)/len(ba),3.0) if ba else 0]

def feats(pid,shuffle=False):
    tonic=key_of(pid)
    if tonic is None: return None
    trs=cur.execute("SELECT ID FROM tTrack WHERE piece=?",(pid,)).fetchall()
    if len(trs)!=2: return None
    avg={t[0]:cur.execute("SELECT AVG(midiNote) FROM tNote WHERE track=?",(t[0],)).fetchone()[0] for t in trs}
    if any(a is None for a in avg.values()): return None
    mt=max(avg,key=lambda t:avg[t]); bt=min(avg,key=lambda t:avg[t])
    mel=load_line(mt,True); bas=load_line(bt,False)
    if len(mel)<30 or len(bas)<20: return None
    if shuffle: mel=shuffle_line(mel); bas=shuffle_line(bas)
    return (tonal_hist(mel,tonic)+tonal_hist(bas,tonic)+rhythm_hist(mel)+rhythm_hist(bas)
            +[seq_frac(mel),seq_frac(bas)]+coord(mel,bas))

def cid_of(**kw):
    if 'fn' in kw: return cur.execute("SELECT ID FROM tComposer WHERE FullName LIKE ? AND ID=?",(kw['fn'],kw['id'])).fetchone()[0]
    return cur.execute("SELECT ID FROM tComposer WHERE Surname=?",(kw['sn'],)).fetchone()[0]
BACH=120; TEL=cid_of(sn='Telemann'); PAC=cid_of(sn='Pachelbel'); ZIP=cid_of(sn='Zipoli')

def collect(cid,shuffle=False):
    out=[]
    for pid in two_track(cid):
        f=feats(pid,shuffle)
        if f: out.append(f)
    return out

print("extracting (indexed, fast) ...")
B=collect(BACH); T=collect(TEL); P=collect(PAC); Z=collect(ZIP)
Bs=collect(BACH,shuffle=True); Ts=collect(TEL,shuffle=True)
print(f"Bach {len(B)}  Telemann {len(T)}  Pachelbel {len(P)}  Zipoli {len(Z)}")

def zscore(groups):
    allX=[r for g in groups for r in g]; d=len(FEAT)
    mu=[mean(r[j] for r in allX) for j in range(d)]; sd=[pstdev(r[j] for r in allX) or 1 for j in range(d)]
    return [[[ (r[j]-mu[j])/sd[j] for j in range(d)] for r in g] for g in groups]
def cen(rows): d=len(FEAT); return [mean(r[j] for r in rows) for j in range(d)]
def dist(a,b): return math.sqrt(sum((a[j]-b[j])**2 for j in range(len(a))))
def loo(A,B_):
    cA=sum(dist(x,cen(A[:i]+A[i+1:]))<dist(x,cen(B_)) for i,x in enumerate(A))/len(A)
    cB=sum(dist(x,cen(B_[:i]+B_[i+1:]))<dist(x,cen(A)) for i,x in enumerate(B_))/len(B_)
    return 0.5*(cA+cB)
def perm_p(A,B_,obs,n=1000):
    pool=A+B_; k=len(A); c=0
    for _ in range(n):
        random.shuffle(pool); c+= dist(cen(pool[:k]),cen(pool[k:]))>=obs
    return c/n

def pair(A,B_,label):
    Az,Bz=zscore([A,B_]); D=dist(cen(Az),cen(Bz))
    return f"{label:22} dist={D:5.2f}  p={perm_p(Az,Bz,D):.3f}  LOO={loo(Az,Bz)*100:4.1f}%"

print("\n=== discrimination (gesture features); every composer pair must separate ===")
for A,nA,Bp,nB in [(B,"Bach",T,"Telemann"),(B,"Bach",P,"Pachelbel"),(B,"Bach",Z,"Zipoli"),
                   (T,"Telemann",P,"Pachelbel"),(T,"Telemann",Z,"Zipoli"),(P,"Pachelbel",Z,"Zipoli")]:
    if len(A)>=8 and len(Bp)>=8: print(pair(A,Bp,f"{nA} vs {nB}"))

# robust Bach-vs-Bach null: average over 20 splits (distance + LOO)
Bz_all=zscore([B])[0]
dists=[]; loos=[]
for _ in range(20):
    random.shuffle(Bz_all); h=len(Bz_all)//2
    dists.append(dist(cen(Bz_all[:h]),cen(Bz_all[h:]))); loos.append(loo(Bz_all[:h],Bz_all[h:]))
print(f"\n=== null (Bach vs Bach, 20 random splits) ===")
print(f"   centroid dist: mean {mean(dists):.2f}   LOO acc: mean {mean(loos)*100:.1f}%  (both must be ~floor / ~50%)")

# order-shuffle test: does scrambling contour collapse Bach-vs-Telemann?
print("\n=== ORDER test: same features on contour-scrambled pieces ===")
print(pair(B,T,"Bach vs Tel (REAL)"))
print(pair(Bs,Ts,"Bach vs Tel (SHUFFLED)"))
print("   if SHUFFLED collapses toward the null, the signal rides on order/contour")
con.close()
