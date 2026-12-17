"""E17: audit the BORG void angular convention. Input: original tar.gz.
Exploratory discovery in constrained realization 1; apply unchanged to 2 and 3.
This tests file-to-file numerical consistency, not astronomical sky calibration.
"""
import argparse, csv, hashlib, io, tarfile
from pathlib import Path
import numpy as np

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("archive", type=Path)
    ap.add_argument("output", type=Path)
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    h=hashlib.sha256()
    with args.archive.open("rb") as f:
        for block in iter(lambda:f.read(2**20),b""): h.update(block)
    records={}
    with tarfile.open(args.archive,"r|gz") as t:
        for m in t:
            for i in (1,2,3):
                for kind,cols in (("centers",(0,1,2,5,7)),("sky_positions",(0,1,2,4))):
                    if f"{kind}_central_constrained_{i}_" in m.name:
                        records[i,kind]=np.loadtxt(io.BytesIO(t.extractfile(m).read()),usecols=cols)
    rows=[]
    for i in (1,2,3):
        c,s=records[i,"centers"],records[i,"sky_positions"]
        assert len(c)==len(s) and np.array_equal(c[:,-1],s[:,-1])
        x,y,z=(c[:,:3]-[700,375,50]).T
        a=np.degrees(np.arctan2(-y,-x))
        b=180-np.degrees(np.arctan2(z,np.hypot(x,y)))
        # Alternative angle columns, not conventional equatorial RA/Dec.
        for name,pred,j in (("theta1",a,0),("theta2",b,1)):
            e=np.abs(pred-s[:,j])
            q=np.percentile(e,[50,90,99,100])
            rows.append([i,"exploratory" if i==1 else "transfer",len(s),name,*q,int(np.sum(e<=.000050001)),h.hexdigest()])
    with (args.output/"e17_void_angles.csv").open("w",newline="") as f:
        w=csv.writer(f); w.writerow(["catalog","role","records","angle","p50_deg","p90_deg","p99_deg","max_deg","within_rounding","input_sha256"]);w.writerows(rows)
    print(*rows,sep="\\n")
if __name__=="__main__": main()
