"""PROVE IT: render 8 bars of 2-voice music per composer by deploying each
composer's MEASURED gesture profile over an IDENTICAL harmonic+phrase frame.

The only thing that differs between the four .mid files is the gesture vocabulary
(tonal-verb + rhythmic-verb distributions, per voice). Same key, meter, chord
progression, phrase arch, cadence. NOT the authored deployment grammar -- this is
a floor test: do the validated profiles alone carry audible character?
"""
import sqlite3, random, struct, os
from collections import defaultdict, Counter
from statistics import mean

DB=r"D:\projects\Barok\barok\db\all.db"
OUT=r"D:\Downloads\gesture_proof"
os.makedirs(OUT, exist_ok=True)
con=sqlite3.connect(DB); cur=con.cursor()
PC={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,
    'Db':1,'Eb':3,'Gb':6,'Ab':8,'Bb':10}
TONAL=['scale_up','scale_down','skip_up','skip_down','neighbour','leap','repeat']
RHY=['run','sustain','dotted','syncope','plain','other']

# ---------- profile extraction (reuse the validated feature logic) ----------
def two_track(cid):
    return [r[0] for r in cur.execute("SELECT p.ID FROM tPiece p JOIN tTrack t ON t.piece=p.ID WHERE p.composer=? GROUP BY p.ID HAVING COUNT(t.ID)=2",(cid,))]
def key_of(pid):
    r=cur.execute("SELECT value FROM tMeta WHERE piece=? AND type='keypitch'",(pid,)).fetchone()
    return PC.get(r[0]) if r and r[0] in PC else None
def load_line(tid,top):
    rows=cur.execute("SELECT Offset,Duration,midiNote,bar,beat FROM tNote WHERE track=? ORDER BY Offset,midiNote",(tid,)).fetchall()
    byon=defaultdict(list)
    for off,dur,m,bar,beat in rows: byon[round(off,4)].append((m,dur,bar,beat))
    ons=sorted(byon); pick=(lambda L:max(L)) if top else (lambda L:min(L))
    return [(o,)+pick(byon[o]) for o in ons]
def tonal_hist(line,tonic):
    # step <=2 st, skip = a 3rd (3-4 st), leap >=5 st (a 4th or wider)
    degs=[m-tonic for _,m,_,_,_ in line]; v=Counter()
    for i in range(len(degs)-3):
        w=degs[i:i+4]; iv=[w[k+1]-w[k] for k in range(3)]; net=w[3]-w[0]
        if sum(1 for x in iv if x==0)>=2:      v['repeat']+=1
        elif any(abs(x)>=5 for x in iv):       v['leap']+=1
        elif all(abs(x)<=2 for x in iv):       # stepwise
            v['scale_up' if net>=2 else 'scale_down' if net<=-2 else 'neighbour']+=1
        else:                                   # contains a 3rd (skip), no leap
            v['skip_up' if net>0 else 'skip_down' if net<0 else 'neighbour']+=1
    t=sum(v.values()) or 1; return [v[k]/t for k in TONAL]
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

def profile(cid):
    mT=[];bT=[];mR=[];bR=[]
    for pid in two_track(cid):
        tonic=key_of(pid)
        if tonic is None: continue
        trs=[r[0] for r in cur.execute("SELECT ID FROM tTrack WHERE piece=?",(pid,))]
        if len(trs)!=2: continue
        avg={t:cur.execute("SELECT AVG(midiNote) FROM tNote WHERE track=?",(t,)).fetchone()[0] for t in trs}
        if any(a is None for a in avg.values()): continue
        mt=max(avg,key=lambda t:avg[t]); bt=min(avg,key=lambda t:avg[t])
        mel=load_line(mt,True); bas=load_line(bt,False)
        if len(mel)<30 or len(bas)<20: continue
        mT.append(tonal_hist(mel,tonic)); bT.append(tonal_hist(bas,tonic))
        mR.append(rhythm_hist(mel));      bR.append(rhythm_hist(bas))
    avgcol=lambda M:[mean(c) for c in zip(*M)]
    return dict(mT=avgcol(mT),bT=avgcol(bT),mR=avgcol(mR),bR=avgcol(bR))

COMPOSERS={'bach':120,'telemann':cur.execute("SELECT ID FROM tComposer WHERE Surname='Telemann'").fetchone()[0],
           'pachelbel':cur.execute("SELECT ID FROM tComposer WHERE Surname='Pachelbel'").fetchone()[0],
           'zipoli':cur.execute("SELECT ID FROM tComposer WHERE Surname='Zipoli'").fetchone()[0]}
PROF={n:profile(c) for n,c in COMPOSERS.items()}
print("MEASURED PROFILES (fraction of gesture-verb usage)")
for n,p in PROF.items():
    print(f"\n{n.upper()}")
    print("  melody tonal :",{TONAL[i]:round(p['mT'][i],2) for i in range(len(TONAL))})
    print("  BASS   tonal :",{TONAL[i]:round(p['bT'][i],2) for i in range(len(TONAL))})
    print("  melody rhythm:",{RHY[i]:round(p['mR'][i],2) for i in range(6)})
    print("  BASS   rhythm:",{RHY[i]:round(p['bR'][i],2) for i in range(6)})
con.close()

# ---------- shared frame ----------
SCALE_PC=[7,9,11,0,2,4,6]                 # G major degrees 1..7 -> pitch classes
def scale_notes(lo,hi): return [m for m in range(lo,hi+1) if m%12 in SCALE_PC]
MEL=scale_notes(64,84)                     # E4..C6
BASS=scale_notes(36,62)                    # C2..D4
CHORD_ROOT=[0,4,5,3,0,4,4,0]               # I V vi IV I V V I  (degree index 0..6)
ARCH=[3,4,5,6,6,5,4,3]                     # melody register target per bar (index offset)
BAR=0.75                                   # 3/4 bar in whole notes

def chord_pcs(r): return {SCALE_PC[r%7],SCALE_PC[(r+2)%7],SCALE_PC[(r+4)%7]}
def nearest(notes,target_idx,pcs=None):
    cand=[i for i,m in enumerate(notes) if pcs is None or m%12 in pcs]
    return min(cand,key=lambda i:abs(i-target_idx))

RHYTHMS={  # (start_in_bar_whole, dur_whole) patterns within a 3/4 bar
 'run':    [(0,.125),(.125,.125),(.25,.125),(.375,.125),(.5,.125),(.625,.125)],
 'plain':  [(0,.25),(.25,.25),(.5,.25)],
 'sustain':[(0,.75)],
 'dotted': [(0,.375),(.375,.125),(.5,.25)],
 'syncope':[(0,.125),(.125,.25),(.375,.25),(.625,.125)],
 'other':  [(0,.5),(.5,.25)],
}
def pick(verbs,probs,rng):
    w=[p+1e-6 for p in probs]; return rng.choices(verbs,weights=w,k=1)[0]

def contour(idx0,n,verb,rng):
    """produce n scale-indices starting near idx0 per the tonal verb
    (index step = one scale degree; skip = a third = +/-2 indices)."""
    out=[idx0]
    for k in range(1,n):
        prev=out[-1]
        if verb=='scale_up':    out.append(prev+1)
        elif verb=='scale_down':out.append(prev-1)
        elif verb=='skip_up':   out.append(prev+2)
        elif verb=='skip_down': out.append(prev-2)
        elif verb=='neighbour': out.append(idx0 + (1 if k%2 else -1))
        elif verb=='leap':      out.append(prev + rng.choice([3,-3,4,-4]))
        else:                   out.append(prev)        # repeat
    return out

def realize(prof,voice,rng):
    notes=[]                                          # (start_whole, midi, dur, vel)
    bass = voice=='bass'
    pooltones = BASS if bass else MEL
    Tverbs = prof['bT'] if bass else prof['mT']
    Rverbs = prof['bR'] if bass else prof['mR']
    for b in range(8):
        r=CHORD_ROOT[b]; pcs=chord_pcs(r)
        # final cadence: force bar7=V approach, bar8=tonic
        rhy = 'plain' if (bass and b>=6) else pick(RHY,Rverbs,rng)
        pat = RHYTHMS[rhy]
        n=len(pat)
        if bass:
            target=nearest(pooltones, 6, {SCALE_PC[r]})   # root low-ish
            tverb=pick(TONAL,Tverbs,rng)
        else:
            target=nearest(pooltones, ARCH[b]+ (len(pooltones)//3), None)
            tverb=pick(TONAL,Tverbs,rng)
        # first note = chord tone near target
        i0=nearest(pooltones,target,pcs)
        idxs=contour(i0,n,tverb,rng)
        # clamp + snap downbeat to chord tone
        idxs=[max(0,min(len(pooltones)-1,x)) for x in idxs]
        idxs[0]=nearest(pooltones,idxs[0],pcs)
        for k,(st,du) in enumerate(pat):
            m=pooltones[idxs[k]]
            if b==7 and k==0:                            # final tonic
                m=nearest(pooltones, idxs[0], {SCALE_PC[0]}); m=pooltones[m]
            vel=86 if st==0 else 70
            notes.append((b*BAR+st, m, du, vel))
    return notes

# ---------- minimal MIDI writer (format 1, harpsichord) ----------
def vlq(n):
    b=[n&0x7f]; n>>=7
    while n: b.append((n&0x7f)|0x80); n>>=7
    return bytes(reversed(b))
def track_chunk(events):                                # events: (tick,bytes)
    events=sorted(events,key=lambda e:e[0]); data=b''; last=0
    for tick,ev in events:
        data+=vlq(tick-last)+ev; last=tick
    data+=vlq(0)+b'\xff\x2f\x00'
    return b'MTrk'+struct.pack('>I',len(data))+data
def voice_events(notes,ch,tpq):
    ev=[(0,bytes([0xc0|ch,6]))]                          # program 6 = harpsichord
    for st,m,du,vel in notes:
        t0=int(round(st*4*tpq)); t1=int(round((st+du)*4*tpq))
        ev.append((t0,bytes([0x90|ch,m,vel]))); ev.append((t1,bytes([0x80|ch,m,0])))
    return ev
def write_midi(path,mel,bas,tpq=480,bpm=104):
    tempo=int(60_000_000/bpm)
    cond=track_chunk([(0,b'\xff\x51\x03'+struct.pack('>I',tempo)[1:]),(0,b'\xff\x58\x04\x03\x02\x18\x08')])
    t1=track_chunk(voice_events(mel,0,tpq)); t2=track_chunk(voice_events(bas,1,tpq))
    hdr=b'MThd'+struct.pack('>IHHH',6,1,3,tpq)
    open(path,'wb').write(hdr+cond+t1+t2)

paths={}
for name,prof in PROF.items():
    rng=random.Random(20260628 + sum(ord(c) for c in name))   # deterministic per composer
    mel=realize(prof,'melody',rng); bas=realize(prof,'bass',rng)
    p=os.path.join(OUT,f"gesture_proof_{name}.mid"); write_midi(p,mel,bas); paths[name]=p
print("\nWROTE:")
for n,p in paths.items(): print("  ",p)
