"""v2: gestures expressed with DIRECTION + SUCCESSION + CONVERSATION.

  DIRECTION   : authored phrase skeleton (register arch toward a goal + cadence);
                gesture selection biased to progress toward the goal.
  SUCCESSION  : per-composer bar-level gesture BIGRAM transitions (the order-borne
                signal the shuffle test isolated), replacing marginal sampling.
  CONVERSATION: joint P(bass-rhythm | melody-rhythm) per bar -> melody runs while
                bass holds, etc. (the coupling, not two soloists).
Same key/meter/progression/arch/cadence for all four composers; only the mined
transition+coordination tables differ.
"""
import sqlite3, random, struct, os
from collections import defaultdict, Counter

DB=r"D:\projects\Barok\barok\db\all.db"
OUT=r"D:\Downloads\gesture_proof_v2"; os.makedirs(OUT,exist_ok=True)
con=sqlite3.connect(DB); cur=con.cursor()
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10}
TONAL=['scale_up','scale_down','skip_up','skip_down','neighbour','leap','repeat']
RHY=['run','sustain','dotted','syncope','plain','other']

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

def bar_tonal(ps):
    if len(ps)<2: return 'repeat'
    iv=[b-a for a,b in zip(ps,ps[1:])]; net=ps[-1]-ps[0]
    if sum(1 for x in iv if x==0)>=max(1,len(iv)//2): return 'repeat'
    if any(abs(x)>=5 for x in iv): return 'leap'
    if all(abs(x)<=2 for x in iv): return 'scale_up' if net>=2 else 'scale_down' if net<=-2 else 'neighbour'
    return 'skip_up' if net>0 else 'skip_down' if net<0 else 'neighbour'
def bar_rhythm(notes):                                  # notes: [(beat,dur)]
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
    Tt={'mel':defaultdict(Counter),'bas':defaultdict(Counter)}     # tonal bigrams
    Rt={'mel':defaultdict(Counter),'bas':defaultdict(Counter)}     # rhythm bigrams
    Co=defaultdict(Counter)                                         # P(bass_rhythm|mel_rhythm)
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
        def seq(barsd):
            tv=[];rv=[]
            for bar in sorted(barsd):
                notes=sorted(barsd[bar]); ps=[m for _,_,m in notes]
                tv.append(bar_tonal(ps)); rv.append(bar_rhythm([(b,d) for b,d,_ in notes]))
            return tv,rv
        mtv,mrv=seq(mb); btv,brv=seq(bb)
        for a,b in zip(mtv,mtv[1:]): Tt['mel'][a][b]+=1
        for a,b in zip(btv,btv[1:]): Tt['bas'][a][b]+=1
        for a,b in zip(mrv,mrv[1:]):
            if a and b: Rt['mel'][a][b]+=1
        for a,b in zip(brv,brv[1:]):
            if a and b: Rt['bas'][a][b]+=1
        for bar in set(mb)&set(bb):
            mr=bar_rhythm([(x,d) for x,d,_ in sorted(mb[bar])]); br=bar_rhythm([(x,d) for x,d,_ in sorted(bb[bar])])
            if mr and br: Co[mr][br]+=1
    return Tt,Rt,Co

COMPOSERS={'bach':120,'telemann':cur.execute("SELECT ID FROM tComposer WHERE Surname='Telemann'").fetchone()[0],
           'pachelbel':cur.execute("SELECT ID FROM tComposer WHERE Surname='Pachelbel'").fetchone()[0],
           'zipoli':cur.execute("SELECT ID FROM tComposer WHERE Surname='Zipoli'").fetchone()[0]}
MINED={n:mine(c) for n,c in COMPOSERS.items()}
con.close()

print("CONVERSATION table  P(bass-rhythm | melody is RUNning)  -- the coupling per composer")
for n,(Tt,Rt,Co) in MINED.items():
    run=Co.get('run',Counter()); tot=sum(run.values()) or 1
    print(f"  {n:10}",{k:round(v/tot,2) for k,v in run.most_common(4)})

# ---------- shared authored frame ----------
SCALE_PC=[7,9,11,0,2,4,6]
def scale_notes(lo,hi): return [m for m in range(lo,hi+1) if m%12 in SCALE_PC]
MEL=scale_notes(64,84); BASS=scale_notes(36,62)
CHORD_ROOT=[0,4,5,3,0,4,4,0]                       # I V vi IV I V V I
ARCH=[0.42,0.52,0.64,0.74,0.66,0.54,0.46,0.34]     # register goal per bar -> peak bar 4
BAR=0.75
def chord_pcs(r): return {SCALE_PC[r%7],SCALE_PC[(r+2)%7],SCALE_PC[(r+4)%7]}
def nearest(notes,idx,pcs=None):
    cand=[i for i,m in enumerate(notes) if pcs is None or m%12 in pcs]; return min(cand,key=lambda i:abs(i-idx))
RHYTHMS={'run':[(0,.125)]*1+[(.125,.125),(.25,.125),(.375,.125),(.5,.125),(.625,.125)],
 'plain':[(0,.25),(.25,.25),(.5,.25)],'sustain':[(0,.75)],
 'dotted':[(0,.375),(.375,.125),(.5,.25)],'syncope':[(0,.125),(.125,.25),(.375,.25),(.625,.125)],'other':[(0,.5),(.5,.25)]}
RHYTHMS['run']=[(0,.125),(.125,.125),(.25,.125),(.375,.125),(.5,.125),(.625,.125)]

def choose(trans, prev, rng, bias=None, fallback=None):
    cnts=trans.get(prev) or Counter(fallback or {})
    if not cnts: cnts=Counter({'neighbour':1})
    items=list(cnts.items())
    w=[c*(bias(v) if bias else 1)+1e-6 for v,c in items]
    return rng.choices([v for v,_ in items],weights=w)[0]
def dir_bias(need):
    up={'scale_up','skip_up'}; dn={'scale_down','skip_down'}
    return lambda v: (3.0 if v in up else 0.3 if v in dn else 1.0) if need>0 else (3.0 if v in dn else 0.3 if v in up else 1.0)
def contour(i0,n,verb,rng):
    out=[i0]
    for k in range(1,n):
        p=out[-1]
        out.append({'scale_up':p+1,'scale_down':p-1,'skip_up':p+2,'skip_down':p-2,
                    'neighbour':i0+(1 if k%2 else -1),'leap':p+rng.choice([3,-3,4,-4])}.get(verb,p))
    return out

def generate(Tt,Rt,Co,rng):
    mel=[];bas=[]; pmt='scale_up';pbt='repeat';pmr='run';pbr='plain'
    for b in range(8):
        r=CHORD_ROOT[b]; pcs=chord_pcs(r); need=1 if b<=3 else -1
        # ---- melody (direction-biased succession) ----
        if b==7: mtv='scale_down'                                  # arrival shape
        else: mtv=choose(Tt['mel'],pmt,rng,bias=dir_bias(need)); pmt=mtv
        mrv=choose(Rt['mel'],pmr,rng); pmr=mrv
        # ---- conversation: bass rhythm responds to melody rhythm ----
        brv=choose(Co,mrv,rng,fallback=Rt['bas'].get(pbr,{'plain':1})); pbr=brv
        btv=choose(Tt['bas'],pbt,rng); pbt=btv
        # cadence overrides
        if b==6: mtv='scale_down'
        mpat=RHYTHMS[mrv]; bpat=RHYTHMS[brv]
        # realize melody
        tgt=int(ARCH[b]*(len(MEL)-1)); i0=nearest(MEL,tgt,pcs)
        idx=[max(0,min(len(MEL)-1,x)) for x in contour(i0,len(mpat),mtv,rng)]; idx[0]=nearest(MEL,idx[0],pcs)
        for k,(st,du) in enumerate(mpat):
            m=MEL[idx[k]]
            if b==7 and k==0: m=MEL[nearest(MEL,idx[0],{SCALE_PC[0]})]
            mel.append((b*BAR+st,m,du,86 if st==0 else 70))
        # realize bass (sustain => one held root = pedal)
        broot=nearest(BASS,6,{SCALE_PC[r]})
        if len(bpat)==1: bas.append((b*BAR,BASS[broot],0.75,80))
        else:
            bidx=[max(0,min(len(BASS)-1,x)) for x in contour(broot,len(bpat),btv,rng)]; bidx[0]=broot
            for k,(st,du) in enumerate(bpat): bas.append((b*BAR+st,BASS[bidx[k]],du,82 if st==0 else 66))
    return mel,bas

# ---------- MIDI writer ----------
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
def write_midi(path,mel,bas,tpq=480,bpm=104):
    tempo=int(60_000_000/bpm)
    cond=chunk([(0,b'\xff\x51\x03'+struct.pack('>I',tempo)[1:]),(0,b'\xff\x58\x04\x03\x02\x18\x08')])
    open(path,'wb').write(b'MThd'+struct.pack('>IHHH',6,1,3,tpq)+cond+chunk(vevents(mel,0,tpq))+chunk(vevents(bas,1,tpq)))

print("\nWROTE (v2):")
for n,(Tt,Rt,Co) in MINED.items():
    rng=random.Random(424242+sum(ord(c) for c in n))
    mel,bas=generate(Tt,Rt,Co,rng)
    p=os.path.join(OUT,f"v2_{n}.mid"); write_midi(p,mel,bas); print("  ",p)
