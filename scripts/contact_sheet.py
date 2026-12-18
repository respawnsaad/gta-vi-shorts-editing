#!/usr/bin/env python3
"""Tile hook/mid/payoff/end frames into one contact sheet via ffmpeg."""
import argparse, json, subprocess, sys
def main():
    a=argparse.ArgumentParser(); a.add_argument("file"); a.add_argument("out"); x=a.parse_args()
    cmd=["ffmpeg","-hide_banner","-y","-i",x.file,"-vf","fps=1/10,scale=270:480,tile=4x1","-frames:v","1",x.out]
    try: out=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
    except FileNotFoundError: print(json.dumps({"error":"ffmpeg not found"})); return 2
    print(json.dumps({"out":x.out,"pass":out.returncode==0})); return out.returncode
if __name__=="__main__": sys.exit(main())
