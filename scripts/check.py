#!/usr/bin/env python3
"""Gate verdicts from probe/qc/claims/rights JSON. Exit 1 on any FAIL."""
import argparse, hashlib, json, os, sys
def load(p): return json.load(open(p)) if p and os.path.exists(p) else {}
def main():
    a=argparse.ArgumentParser(); a.add_argument("--probe"); a.add_argument("--qc")
    a.add_argument("--claims"); a.add_argument("--rights"); a.add_argument("--provenance")
    x=a.parse_args(); p,q,c,r=load(x.probe),load(x.qc),load(x.claims),load(x.rights)
    gates={}
    if p:
        gates["format_1080x1920"]=p.get("width")==1080 and p.get("height")==1920
        gates["pix_fmt_yuv420p"]=p.get("pix_fmt")=="yuv420p"
        gates["bt709_tags"]=(p.get("color_space")=="bt709" and p.get("color_primaries")=="bt709"
                             and p.get("color_transfer")=="bt709" and p.get("color_range")=="tv")
        gates["duration_20_45_target"]=20<=p.get("duration",0)<=45
        gates["not_vfr"]=not p.get("vfr_suspected")
    if q:
        gates["loudness"]=bool(q.get("loudness_pass")); gates["captions_diff0"]=q.get("caption_diff")==0
        gates["hook_payoff_80"]=q.get("payoff_pct",999)<=80
        gates["originality_delta"]=q.get("originality_delta_min",0)>0
        gates["cover_readable_160"]=bool(q.get("cover_readable_160"))
    if isinstance(c,list) and c:
        gates["claims_sourced"]=all(i.get("source_url") and i.get("status") and i.get("expiry") for i in c)
        gates["no_leak_spoiler"]=all(not i.get("leaked") and not i.get("spoiler_isolated") for i in c)
    if r:
        gates["rights_complete"]=all(str(r.get(k,"")).strip() for k in
            ["source","creator","permission_basis","music_licence","ai_disclosure","credit"])
    out={"gates":gates,"pass":bool(gates) and all(gates.values())}
    if x.provenance:
        h=hashlib.sha256()
        for f in [x.claims,x.qc,x.probe]:
            if f and os.path.exists(f): h.update(open(f,"rb").read())
        out["provenance_sha256"]=h.hexdigest()
        json.dump(out,open(x.provenance,"w"),indent=2)
    print(json.dumps(out,indent=2)); return 0 if out["pass"] else 1
if __name__=="__main__": sys.exit(main())
