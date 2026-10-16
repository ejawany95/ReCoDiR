#!/usr/bin/env python3
"""Run the 15 nonempty availability subsets on the same test-case list."""
import argparse
import csv
from pathlib import Path
import numpy as np
import torch
from Model.RECORE_FULL_T2_model import build_model
from recore.data import parse_split,load_case,MASKS_15,mask_name
from recore.inference import load_checkpoint,sliding_window_predict
from recore.metrics import dice_regions

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--datapath',required=True)
    ap.add_argument('--test-file',required=True)
    ap.add_argument('--resume',required=True,help='Trusted checkpoint')
    ap.add_argument('--savepath',default='results')
    ap.add_argument('--base-ch',type=int,default=8)
    ap.add_argument('--patch-size',type=int,default=128)
    ap.add_argument('--overlap',type=float,default=0.5)
    ap.add_argument('--num-cases',type=int,default=0,help='0 = all')
    args=ap.parse_args()
    cases=parse_split(args.test_file)
    if args.num_cases>0:cases=cases[:args.num_cases]
    out=Path(args.savepath);out.mkdir(parents=True,exist_ok=True)
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    model=build_model('RC_FULL_T2',base=args.base_ch,num_cls=4).to(dev)
    ck=load_checkpoint(model,args.resume,device=dev,strict=True)
    model.eval()
    print(f'Loaded checkpoint from epoch={ck.get("epoch","unknown")}; evaluating {len(cases)} cases x 15 masks')
    rows=[]
    for mask in MASKS_15:
        m=torch.tensor([mask],device=dev,dtype=torch.bool)
        for case,_ in cases:
            x,y=load_case(args.datapath,case)
            x=torch.from_numpy(x).unsqueeze(0).to(dev)
            pred=sliding_window_predict(model,x,m,args.patch_size,args.overlap).argmax(1)[0].cpu().numpy()
            score=dice_regions(pred,y)
            rows.append({'case':case,'mask_bits':''.join(map(str,mask)),'modalities':mask_name(mask),**score})
            print(f'{case:24} {mask_name(mask):28} WT={score["WT"]:.4f} TC={score["TC"]:.4f} ET={score["ET"]:.4f}')
    fields=['case','mask_bits','modalities','WT','TC','ET','AVG3']
    with (out/'per_case_mask.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader();wr.writerows(rows)
    means=[]
    for m in MASKS_15:
        bits=''.join(map(str,m));rr=[r for r in rows if r['mask_bits']==bits]
        if not rr:continue
        means.append({'mask_bits':bits,'modalities':mask_name(m),
                      **{k:float(np.mean([r[k] for r in rr])) for k in ('WT','TC','ET','AVG3')}})
    with (out/'per_mask_means.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=['mask_bits','modalities','WT','TC','ET','AVG3']);wr.writeheader();wr.writerows(means)
    if means:
        print('Macro-average across 15 subsets:',{k:round(float(np.mean([r[k] for r in means])),4) for k in ('WT','TC','ET','AVG3')})
    print('Saved:',out)

if __name__=='__main__':main()
