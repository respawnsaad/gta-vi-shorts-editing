#!/usr/bin/env python3
"""Chunk aligned words into captions; verify caption text == script (diff=0).
Words JSON: [{"word":"Hello","start":0.0,"end":0.4},...] from forced alignment.
Script text is truth; this tool never invents words."""
import argparse, json, re, sys
def norm(s): return re.sub(r"[^a-z0-9 ]","",s.lower()).split()
def ts(t,ass=False):
    t=max(0,t); h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}" if ass else f"{h:02d}:{m:02d}:{s:06.3f}".replace(".",",")
def chunk(words):
    cues=[]; cur=[]
    for i,w in enumerate(words):
        cur.append(w); text=" ".join(c["word"] for c in cur)
        dur=cur[-1]["end"]-cur[0]["start"]
        nxt=words[i+1] if i+1<len(words) else None
        pause=(nxt["start"]-w["end"]) if nxt else 9
        end = len(cur)>=5 or len(text)>=26 or dur>=2.6 or w["word"].rstrip().endswith((".","?","!",":")) or (w["word"].rstrip().endswith((",",";")) and len(cur)>=2) or pause>0.22
        if end: cues.append(cur); cur=[]
    if cur: cues.append(cur)
    # Fix flash cues: merge a <0.8s cue into previous (or next) when possible.
    merged=[]
    for c in cues:
        dur=c[-1]["end"]-c[0]["start"]
        if merged and dur<0.8 and len(merged[-1])+len(c)<=7:
            merged[-1]=merged[-1]+c
        else:
            merged.append(c)
    return merged
def main():
    a=argparse.ArgumentParser(); a.add_argument("--script",required=True); a.add_argument("--words",required=True)
    a.add_argument("--srt"); a.add_argument("--ass"); a.add_argument("--json",action="store_true"); x=a.parse_args()
    script=open(x.script).read(); words=json.load(open(x.words))
    cap=" ".join(w["word"] for w in words)
    diff = norm(script)!=norm(cap)
    cues=chunk(words); warnings=[]
    for c in cues:
        text=" ".join(w["word"] for w in c); dur=max(c[-1]["end"]-c[0]["start"],0.01)
        if len(text)/dur>20: warnings.append(f"CPS {len(text)/dur:.1f}: {text}")
        if dur<0.8: warnings.append(f"flash cue {dur:.2f}s: {text}")
    if x.srt:
        with open(x.srt,"w") as f:
            for i,c in enumerate(cues,1):
                f.write(f"{i}\n{ts(c[0]['start'])} --> {ts(c[-1]['end'])}\n{' '.join(w['word'] for w in c)}\n\n")
    if x.ass:
        with open(x.ass,"w") as f:
            f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\nStyle: Default,Arial,64,&H00FFFFFF,&H00000000,&H64000000,1,3,0,2,90,90,420\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
            for c in cues:
                f.write(f"Dialogue: 0,{ts(c[0]['start'],True)},{ts(c[-1]['end'],True)},Default,{' '.join(w['word'] for w in c)}\n")
    r={"cues":len(cues),"diff":diff,"warnings":warnings,"pass":(not diff and not warnings)}
    print(json.dumps(r,indent=2)); return 0 if r["pass"] else 1
if __name__=="__main__": sys.exit(main())
