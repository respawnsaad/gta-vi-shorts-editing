#!/usr/bin/env python3
"""Validate rights.json completeness. Guidance only, not legal advice."""
import argparse, json, sys
REQ=["source","creator","permission_basis","music","music_licence","footage_rights","ai_disclosure","credit"]
def main():
    a=argparse.ArgumentParser(); a.add_argument("file"); x=a.parse_args()
    d=json.load(open(x.file)); missing=[k for k in REQ if not str(d.get(k,"")).strip()]
    bad=[]
    if str(d.get("permission_basis","")).lower() in ("none","unknown","assumed"): bad.append("permission_basis not established")
    if str(d.get("music_licence","")).lower() in ("none","unknown","assumed","radio","in-game"): bad.append("music licence unsafe")
    r={"missing":missing,"unsafe":bad,"pass":not missing and not bad}
    print(json.dumps(r,indent=2)); return 0 if r["pass"] else 1
if __name__=="__main__": sys.exit(main())
