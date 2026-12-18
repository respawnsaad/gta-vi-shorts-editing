#!/usr/bin/env python3
"""Probe media with ffprobe; print JSON summary. Read-only."""
import argparse, json, subprocess, sys
def main():
    a=argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--json",action="store_true"); x=a.parse_args()
    cmd=["ffprobe","-v","error","-show_streams","-show_format","-of","json",x.file]
    try: out=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
    except FileNotFoundError: print(json.dumps({"error":"ffprobe not found"})); return 2
    if out.returncode: print(json.dumps({"error":out.stderr.strip()[:500]})); return 1
    d=json.loads(out.stdout); v=next((s for s in d.get("streams",[]) if s.get("codec_type")=="video"),{})
    au=next((s for s in d.get("streams",[]) if s.get("codec_type")=="audio"),{})
    def fps(r):
        try:
            n,dn=r.split("/"); return round(int(n)/int(dn),3) if int(dn) else None
        except Exception: return None
    r={"file":x.file,"duration":float(d.get("format",{}).get("duration",0) or 0),
       "width":v.get("width"),"height":v.get("height"),"codec":v.get("codec_name"),
       "pix_fmt":v.get("pix_fmt"),"fps":fps(v.get("avg_frame_rate","0/1")),
       "r_fps":fps(v.get("r_frame_rate","0/1")),
       "color_space":v.get("color_space"),"color_primaries":v.get("color_primaries"),
       "color_transfer":v.get("color_transfer"),"color_range":v.get("color_range"),
       "audio_codec":au.get("codec_name"),"sample_rate":au.get("sample_rate")}
    r["vfr_suspected"]=bool(r["fps"] and r["r_fps"] and abs(r["fps"]-r["r_fps"])>0.5)
    print(json.dumps(r,indent=2)); return 0
if __name__=="__main__": sys.exit(main())
