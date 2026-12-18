#!/usr/bin/env python3
"""Measure integrated loudness/true peak of FINAL file via ffmpeg loudnorm."""
import argparse, json, re, subprocess, sys
def main():
    a=argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("--json",action="store_true"); x=a.parse_args()
    cmd=["ffmpeg","-hide_banner","-i",x.file,"-vn","-af","loudnorm=I=-14:TP=-1:LRA=11:print_format=json","-f","null","-"]
    try: out=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
    except FileNotFoundError: print(json.dumps({"error":"ffmpeg not found"})); return 2
    m=re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",out.stderr,re.S)
    if not m: print(json.dumps({"error":"loudnorm parse failed","detail":out.stderr[-500:]})); return 1
    d=json.loads(m.group(0)); i=float(d["input_i"]); tp=float(d["input_tp"]); lra=float(d["input_lra"])
    r={"integrated_lufs":i,"true_peak_dbtp":tp,"lra":lra,
       "pass":(-14.5<=i<=-13.5 and tp<=-1.0 and lra<=11)}
    print(json.dumps(r,indent=2)); return 0 if r["pass"] else 1
if __name__=="__main__": sys.exit(main())
