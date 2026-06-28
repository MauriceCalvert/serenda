"""v3 (fixed): MOTIVIC IDENTITY + IMITATION.

A single authored, contoured SUBJECT (the melodic vocab is shared across these
composers, so the subject is shared) RECURS in the lead through the 8 bars.
The composer difference is the COUNTERPOINT, all mined:
  - imitation degree  P(bass runs | mel runs): how often the bass ANSWERS the
    subject (Bach 0.59 > Pachelbel 0.46 >> Telemann 0.11 > Zipoli 0.09);
  - bass-sustain fraction: accompanimental bass = held pedal (Zipoli) vs
    functional root+fifth (Telemann).
Same key/meter/progression/arch/cadence for all four.
"""
import sqlite3, random, struct, os
from collections import defaultdict, Counter

DB=r"D:\projects\Barok\barok\db\all.db"
OUT=r"D:\Downloads\gesture_proof_v3"; os.makedirs(OUT,exist_ok=True)
con=sqlite3.connect(DB); cur=con.cursor()
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10}

def two_track(cid): return [r[0] for r in cur.execute("SELECT p.ID FROM tPiece p JOIN tTrack t ON t.piece=p.ID WHERE p.composer=? GROUP BY p.ID HAVING COUNT(t.ID)=2",(cid,))]
def key_of(pid):
    r=cur.execute("SELECT value FROM tMeta WHERE piece=? AND type='keypitch'",(pid,)).fetchone()
    return PC.get(r[0]) if r and r[0] in PC else None
def load_line(tid,top):
    rows=cur.execute("SELECT Offset,Duration,midiNote,bar,beat FROM tNote WHERE track=? ORDER BY Offset,midiNote",(tid,)).fetchall()
    byon=defaultdict(list)
    for off,dur,m,bar,beat in rows: byon[round(off,4)].append((m,dur,bar,beat))
    ons=sorted(byon); pick=(lambda L:max(L)) if top else (lambda L:min(L))
    return [(o,)+pick(byon[o]) for o in ons]
def bar_rhythm(notes):
    n=len(notes)
    if n==0: return None
    if n==1: return 'sustain'
    durs=[d for _,d in notes]; short=sum(1 for d in durs if d<=0.125)
    off=sum(1 for b,_ in notes if b is not None and abs(b-round(b))>0.01)
    if any(abs(d1-3*d2)<1e-6 for d1,d2 in zip(durs,durs[1:])): return 'dotted'
    if short>=n*0.6 and n>=4: return 'run'
    if off>=2: return 'syncope'
    if all(abs(d-0.25)<1e-6 for d in durs): return 'plain'
    return 'other'

def mine(cid):
    Co=defaultdict(Counter); brc=Counter()
    for pid in two_track(cid):
        if key_of(pid) is None: continue
        trs=[r[0] for r in cur.execute("SELECT ID FROM tTrack WHERE piece=?",(pid,))]
        if len(trs)!=2: continue
        avg={t:cur.execute("SELECT AVG(midiNote) FROM tNote WHERE track=?",(t,)).fetchone()[0] for t in trs}
        if any(a is None for a in avg.values()): continue
        mt=max(avg,key=lambda t:avg[t]); bt=min(avg,key=lambda t:avg[t])
        def bars(line):
            d=defaultdict(list)
            for off,m,dur,bar,beat in line:
                if bar is not None: d[bar].append((beat,dur,m))
            return d
        mb=bars(load_line(mt,True)); bb=bars(load_line(bt,False))
        for bar in bb: brc[bar_rhythm([(x,d) for x,d,_ in sorted(bb[bar])])]+=1
        for bar in set(mb)&set(bb):
            mr=bar_rhythm([(x,d) for x,d,_ in sorted(mb[bar])]); br=bar_rhythm([(x,d) for x,d,_ in sorted(bb[bar])])
            if mr and br: Co[mr][br]+=1
    run=Co.get('run',Counter()); imit=run.get('run',0)/(sum(run.values()) or 1)
    bsus=brc.get('sustain',0)/(sum(brc.values()) or 1)
    return dict(imit=imit,bsus=bsus)

COMPOSERS={'bach':120,'telemann':cur.execute("SELECT ID FROM tComposer WHERE Surname='Telemann'").fetchone()[0],
           'pachelbel':cur.execute("SELECT ID FROM tComposer WHERE Surname='Pachelbel'").fetchone()[0],
           'zipoli':cur.execute("SELECT ID FROM tComposer WHERE Surname='Zipoli'").fetchone()[0]}
MINED={n:mine(c) for n,c in COMPOSERS.items()}
con.close()
print("per-composer counterpoint params (mined)")
for n,d in MINED.items():
    style = 'CONTRAPUNTAL: bass answers ~%.0f%% of statements'%(d['imit']*100) if d['imit']>=0.25 else ('accompanimental: PEDAL bass' if d['bsus']>0.12 else 'accompanimental: functional bass')
    print(f"  {n:10} imit={d['imit']:.2f} bass_sustain={d['bsus']:.2f}  -> {style}")

# ---------- shared frame ----------
SCALE_PC=[7,9,11,0,2,4,6]
def scale_notes(lo,hi): return [m for m in range(lo,hi+1) if m%12 in SCALE_PC]
MEL=scale_notes(64,84); BASS=scale_notes(38,64)
CHORD_ROOT=[0,4,5,3,0,4,4,0]
ARCH=[0.42,0.52,0.64,0.74,0.66,0.54,0.46,0.34]
BAR=0.75
SUBJECT_OFFS=[0,4,3,2,1,0]                              # authored: leap up a 5th, run down
SUBJECT_RH=[(0,.125),(.125,.125),(.25,.125),(.375,.125),(.5,.125),(.625,.125)]
def chord_pcs(r): return {SCALE_PC[r%7],SCALE_PC[(r+2)%7],SCALE_PC[(r+4)%7]}
def nearest(notes,idx,pcs=None):
    cand=[i for i,m in enumerate(notes) if pcs is None or m%12 in pcs]; return min(cand,key=lambda i:abs(i-idx))
def contour(i0,n,verb,rng):
    out=[i0]
    for k in range(1,n):
        p=out[-1]; out.append({'up':p+1,'down':p-1}.get(verb,p))
    return out
def state_motif(pool,target,chord,t0,vel0):
    base=nearest(pool,target,chord); out=[]
    for k,(st,du) in enumerate(SUBJECT_RH):
        i=max(0,min(len(pool)-1,base+SUBJECT_OFFS[k])); out.append((t0+st,pool[i],du,vel0 if st==0 else vel0-14))
    return out
def run_fill(pool,target,chord,need,t0,rng,vel0=74):
    idx=contour(nearest(pool,target,chord),6,'up' if need>0 else 'down',rng)
    idx=[max(0,min(len(pool)-1,x)) for x in idx]; idx[0]=nearest(pool,idx[0],chord)
    return [(t0+st,pool[idx[k]],du,vel0 if st==0 else vel0-12) for k,(st,du) in enumerate([(j*.125,.125) for j in range(6)])]

def generate(imit,bsus,rng):
    mel=[];bas=[]; contrapuntal=imit>=0.25
    for b in range(8):
        r=CHORD_ROOT[b]; pcs=chord_pcs(r); need=1 if b<=3 else -1; t0=b*BAR
        mtgt=int(ARCH[b]*(len(MEL)-1))
        # LEAD: subject at 0,2,4; connective 1,5; cadence 6,7
        if b in (0,2,4):  mel+=state_motif(MEL,mtgt,pcs,t0,88)
        elif b==7:        mel.append((t0,MEL[nearest(MEL,int(0.30*len(MEL)),{SCALE_PC[0]})],0.75,84))
        elif b==6:        mel+=run_fill(MEL,mtgt,pcs,-1,t0,rng,80)
        else:             mel+=run_fill(MEL,mtgt,pcs,need,t0,rng,78)
        # FOLLOWER
        btgt=int(0.5*(len(BASS)-1))
        if contrapuntal:
            answer = b in (1,3,5) and rng.random()<imit+0.15      # answer the subject
            if answer:      bas+=state_motif(BASS,btgt,pcs,t0,82)
            elif b==7:      bas.append((t0,BASS[nearest(BASS,int(0.2*len(BASS)),{SCALE_PC[0]})],0.75,80))
            else:           bas+=run_fill(BASS,btgt,pcs,-need,t0,rng,70)   # active counter-motion
        else:
            root=BASS[nearest(BASS,int(0.4*len(BASS)),{SCALE_PC[r]})]
            if bsus>0.12:   bas.append((t0,root,0.75,78))                  # PEDAL (Zipoli)
            else:                                                         # functional root+fifth (Telemann)
                bas.append((t0,root,0.25,80)); fifth=BASS[nearest(BASS,int(0.6*len(BASS)),{SCALE_PC[(r+4)%7]})]
                bas.append((t0+0.25,fifth,0.25,64)); bas.append((t0+0.5,fifth,0.25,64))
    return mel,bas

# ---------- MIDI ----------
def vlq(n):
    b=[n&0x7f]; n>>=7
    while n: b.append((n&0x7f)|0x80); n>>=7
    return bytes(reversed(b))
def chunk(ev):
    ev=sorted(ev,key=lambda e:e[0]); d=b'';last=0
    for t,e in ev: d+=vlq(t-last)+e; last=t
    return b'MTrk'+struct.pack('>I',len(d)+4)+d+vlq(0)+b'\xff\x2f\x00'
def vevents(notes,ch,tpq):
    ev=[(0,bytes([0xc0|ch,6]))]
    for st,m,du,vel in notes:
        ev.append((int(round(st*4*tpq)),bytes([0x90|ch,m,vel]))); ev.append((int(round((st+du)*4*tpq)),bytes([0x80|ch,m,0])))
    return ev
def write_midi(path,mel,bas,tpq=480,bpm=100):
    tempo=int(60_000_000/bpm)
    cond=chunk([(0,b'\xff\x51\x03'+struct.pack('>I',tempo)[1:]),(0,b'\xff\x58\x04\x03\x02\x18\x08')])
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,1,3,tpq)+cond+chunk(vevents(mel,0,tpq))+chunk(vevents(bas,1,tpq)))

print("\nWROTE (v3):")
for n,d in MINED.items():
    rng=random.Random(990001+sum(ord(c) for c in n)*13)
    mel,bas=generate(d['imit'],d['bsus'],rng)
    p=os.path.join(OUT,f"v3_{n}.mid"); write_midi(p,mel,bas); print("  ",p)
