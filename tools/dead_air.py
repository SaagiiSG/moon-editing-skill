"""Find dead air between speech bursts and propose cut points (outdoor clips whose room tone sits above `edl` noise_db, where build_edl trims nothing).

Why: outdoor test clips had gaps of 1-4 s at room tone -31 to -41 dB; `edl` with noise_db -34 / -38 kept almost all of it. ASR word times are stretched across such
pauses ("word[7.18-11.56]"), so find the gaps from the loudness, not from the ASR.

usage: python3 tools/dead_air.py <slug> <threshold_db> <min_gap_s> <keep_after_s> <keep_before_s> <start_s> <end_s>
  e.g. python3 tools/dead_air.py my-reel -31 0.9 0.18 0.22 1.02 84.95
Reads projects/<slug>/assets/source.mov; prints each proposed cut with the dB at both cut points (want about -36 or lower), and writes work/segs.json
(the kept [start, end] segments) to turn into edl-plan.json. Bursts closer than 0.12 s are merged. Always check each join with tools/join_check.py afterwards.
"""
import sys, json, subprocess, numpy as np
slug, thr, mingap, L, R = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
start_t, end_t = float(sys.argv[6]), float(sys.argv[7])
f=f'projects/{slug}/assets/source.mov'
raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
x = np.frombuffer(raw,dtype=np.int16).astype(np.float64)/32768
hop=320; win=400; n=(len(x)-win)//hop
db=np.array([20*np.log10(np.sqrt(np.mean(x[i*hop:i*hop+win]**2))+1e-9) for i in range(n)])
on=db>thr
runs=[];i=0
while i<n:
    if on[i]:
        j=i
        while j<n and on[j]: j+=1
        if runs and i*0.02-runs[-1][1]<0.12: runs[-1][1]=j*0.02
        else: runs.append([i*0.02,j*0.02])
        i=j
    else: i+=1
cuts=[]
for (a0,a1),(b0,b1) in zip(runs,runs[1:]):
    if a1<start_t or b0>end_t: continue
    if b0-a1>=mingap:
        cuts.append((round(a1+L,2), round(b0-R,2)))
def lvl(t): 
    k=int(t/0.02); return db[max(0,k-1):k+2].mean()
segs=[]; cur=start_t
for k,(c0,c1) in enumerate(cuts):
    segs.append((cur,c0)); cur=c1
segs.append((cur,end_t))
for k,(c0,c1) in enumerate(cuts):
    print('cut %5.2f -> %5.2f (removes %.2f s)  dB at left %.1f right %.1f'%(c0,c1,c1-c0,lvl(c0),lvl(c1)))
print('kept %.2f s of %.2f'%(sum(b-a for a,b in segs), end_t-start_t))
json.dump(segs,open(f'projects/{slug}/work/segs.json','w'))
