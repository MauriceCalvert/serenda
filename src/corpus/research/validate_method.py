"""METHOD VALIDATION: do decoupled rhythmic + tonal GESTURE profiles separate
Bach from Telemann (must) without separating Bach from himself (must not)?

Corpus: all.db, 2-track pieces only (operator: 2-voice only, ALL genres mixed -
composer identity must show THROUGH genre; if genre fools it, the algo is faulty).
  Bach   = composer 120 (446 two-voice pieces)
  Telemann (49 two-voice pieces)

The gesture-verb PROFILE here is only the measuring instrument for validation;
the gestures remain the generative substance. Features are transposition- and
tempo-invariant (scale degrees + notated durations), rate-normalized.
"""
import sqlite3, random, math
from collections import defaultdict, Counter
from statistics import mean, pstdev

random.seed(1729)
DB=r"D:\projects\Barok\barok\db\all.db"
con=sqlite3.connect(DB); cur=con.cursor()
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,
    'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10}

TONAL_VERBS=['ascent','descent','turn','neighbour','leap','repeat']
RHY_VERBS=['run','sustain','dotted','syncope','plain','other']

def two_track_pieces(cid):
    return [r[0] for r in cur.execute(
        """SELECT p.ID FROM tPiece p JOIN tTrack t ON t.piece=p.ID
           WHERE p.composer=? GROUP BY p.ID HAVING COUNT(t.ID)=2""",(cid,))]

def key_of(pid):
    r=cur.execute("SELECT value FROM tMeta WHERE piece=? AND type='keypitch'",(pid,)).fetchone()
    return PC.get(r[0]) if r and r[0] in PC else None

def load_line(tid, top):
    rows=cur.execute("SELECT Offset,Duration,midiNote,bar,beat FROM tNote WHERE track=? ORDER BY Offset,midiNote",(tid,)).fetchall()
    byon=defaultdict(list)
    for off,dur,m,bar,beat in rows: byon[round(off,4)].append((m,dur,bar,beat))
    ons=sorted(byon)
    pick=(lambda L:max(L)) if top else (lambda L:min(L))
    line=[(o,)+pick(byon[o]) for o in ons]   # off,midi,dur,bar,beat
    return line

def tonal_hist(line, tonic):
    degs=[(m-tonic) for _,m,_,_,_ in line]      # semitone above tonic (running)
    verbs=Counter()
    for i in range(len(degs)-3):
        w=degs[i:i+4]; iv=[w[k+1]-w[k] for k in range(3)]
        net=w[3]-w[0]
        if any(abs(x)>=3 for x in iv):           verbs['leap']+=1
        elif sum(1 for x in iv if x==0)>=2:      verbs['repeat']+=1
        elif all(x>0 for x in iv) or (net>=2 and all(x>=0 for x in iv)): verbs['ascent']+=1
        elif all(x<0 for x in iv) or (net<=-2 and all(x<=0 for x in iv)): verbs['descent']+=1
        elif abs(net)<=1:                        verbs['neighbour']+=1
        else:                                    verbs['turn']+=1
    tot=sum(verbs.values()) or 1
    return [verbs[v]/tot for v in TONAL_VERBS]

def seq_fraction(line, tonic):
    p=[m for _,m,_,_,_ in line]; iv=[b-a for a,b in zip(p,p[1:])]
    cov=0
    for L in (3,2):
        for i in range(len(iv)-2*L+1):
            if iv[i:i+L]==iv[i+L:i+2*L] and iv[i:i+L]!=[0]*L:
                cov+=1
    return cov/(len(iv) or 1)

def rhythm_hist(line):
    verbs=Counter()
    for k,(off,m,dur,bar,beat) in enumerate(line):
        d=round(dur/0.0625)                       # 16th units
        nxt=line[k+1][2] if k+1<len(line) else None
        phase=(beat-round(beat)) if beat is not None else 0.0
        dotted = d in (3,6,12,24) or (nxt and abs(dur-3*nxt)<1e-6)
        if dotted:                       verbs['dotted']+=1
        elif abs(phase)>0.01 and d>=4:   verbs['syncope']+=1
        elif d>=8:                       verbs['sustain']+=1
        elif d<=2:                       verbs['run']+=1
        elif d==4:                       verbs['plain']+=1
        else:                            verbs['other']+=1
    tot=sum(verbs.values()) or 1
    return [verbs[v]/tot for v in RHY_VERBS]

def coordination(mel,bas):
    ma=sorted(set(round(o,4) for o,_,_,_,_ in mel))
    ba=sorted(set(round(o,4) for o,_,_,_,_ in bas))
    ms,bs=set(ma),set(ba)
    sync=len(ms&bs)/len(ms) if ms else 0
    mtop={round(o,4):m for o,m,_,_,_ in mel}; bbot={round(o,4):m for o,m,_,_,_ in bas}
    sh=set(mtop)&set(bbot); gaps=[mtop[o]-bbot[o] for o in sh]
    gap=mean(gaps)/12 if gaps else 0
    mb=len(ma)/len(ba) if ba else 0
    return [sync, gap, min(mb,3.0)]

FEAT_NAMES=( ['mT_'+v for v in TONAL_VERBS]+['bT_'+v for v in TONAL_VERBS]
           + ['mR_'+v for v in RHY_VERBS]+['bR_'+v for v in RHY_VERBS]
           + ['mSeq','bSeq','sync','gap','mb'] )

def features(pid):
    tonic=key_of(pid)
    if tonic is None: return None
    trs=cur.execute("SELECT ID FROM tTrack WHERE piece=?",(pid,)).fetchall()
    if len(trs)!=2: return None
    avg={t[0]:cur.execute("SELECT AVG(midiNote) FROM tNote WHERE track=?",(t[0],)).fetchone()[0] for t in trs}
    if any(v is None for v in avg.values()): return None
    mt=max(avg,key=lambda t:avg[t]); bt=min(avg,key=lambda t:avg[t])
    mel=load_line(mt,True); bas=load_line(bt,False)
    if len(mel)<30 or len(bas)<20: return None
    return ( tonal_hist(mel,tonic)+tonal_hist(bas,tonic)
           + rhythm_hist(mel)+rhythm_hist(bas)
           + [seq_fraction(mel,tonic),seq_fraction(bas,tonic)]
           + coordination(mel,bas) )

bach_id=cur.execute("SELECT ID FROM tComposer WHERE FullName LIKE '%Friedemann Bach%' AND ID=120").fetchone()[0]
tel_id=cur.execute("SELECT ID FROM tComposer WHERE Surname='Telemann'").fetchone()[0]

def collect(cid):
    out=[]
    for pid in two_track_pieces(cid):
        f=features(pid)
        if f is not None: out.append(f)
    return out

print("extracting features (this reads ~500 pieces from a 3GB db) ...")
B=collect(bach_id); T=collect(tel_id)
print(f"Bach usable: {len(B)}   Telemann usable: {len(T)}   features: {len(FEAT_NAMES)}")

# z-score across the pooled set
allX=B+T; n=len(allX); d=len(FEAT_NAMES)
mu=[mean(r[j] for r in allX) for j in range(d)]
sd=[pstdev(r[j] for r in allX) or 1 for j in range(d)]
def z(r): return [(r[j]-mu[j])/sd[j] for j in range(d)]
Bz=[z(r) for r in B]; Tz=[z(r) for r in T]

def centroid(rows): return [mean(r[j] for r in rows) for j in range(d)]
def dist(a,b): return math.sqrt(sum((a[j]-b[j])**2 for j in range(d)))

cB,cT=centroid(Bz),centroid(Tz)
D_obs=dist(cB,cT)

# permutation test: shuffle composer labels, recompute centroid distance
pool=Bz+Tz; nB=len(Bz)
perm=[]
for _ in range(2000):
    random.shuffle(pool)
    perm.append(dist(centroid(pool[:nB]),centroid(pool[nB:])))
p_perm=sum(1 for x in perm if x>=D_obs)/len(perm)

# Bach-vs-Bach null: random split of Bach into two halves
splits=[]
for _ in range(2000):
    random.shuffle(Bz); h=len(Bz)//2
    splits.append(dist(centroid(Bz[:h]),centroid(Bz[h:])))

# leave-one-out nearest-centroid classification, Bach vs Telemann (balanced acc)
def loo(A,B_):
    correctA=correctB=0
    for i,x in enumerate(A):
        rest=A[:i]+A[i+1:]
        correctA+= dist(x,centroid(rest))<dist(x,centroid(B_))
    for i,x in enumerate(B_):
        rest=B_[:i]+B_[i+1:]
        correctB+= dist(x,centroid(rest))<dist(x,centroid(A))
    return 0.5*(correctA/len(A)+correctB/len(B_))
bal=loo(Bz,Tz)

# null classification: split Bach into two fake "composers"
random.shuffle(Bz); h=len(Bz)//2
bal_null=loo(Bz[:h],Bz[h:])

# top discriminating features
diffs=sorted(((cT[j]-cB[j],FEAT_NAMES[j]) for j in range(d)), key=lambda t:-abs(t[0]))

print("\n"+"="*70)
print("RESULT")
print("="*70)
print(f"Bach<->Telemann centroid distance (z-space):  {D_obs:.2f}")
print(f"  permutation-null p-value (P[shuffled >= obs]): {p_perm:.4f}")
print(f"  Bach<->Bach split distance:  mean {mean(splits):.2f}  sd {pstdev(splits):.2f}  max {max(splits):.2f}")
print(f"  => Bach/Telemann is {D_obs/mean(splits):.1f}x the typical Bach-vs-himself split")
print(f"\nLeave-one-out balanced accuracy  Bach vs Telemann: {bal*100:.1f}%   (chance 50%)")
print(f"Leave-one-out balanced accuracy  Bach vs Bach(null): {bal_null*100:.1f}%   (must be ~50%)")
print("\nTop discriminating gesture features (+ = more Telemann, - = more Bach):")
for delta,nm in diffs[:12]:
    print(f"   {delta:+.2f}  {nm}")
con.close()
