#!/usr/bin/env python3
"""Predict on a single preprocessed [H,W,D,4] MRI .npy volume."""
import argparse
from pathlib import Path
import numpy as np
import torch
from Model.RECORE_FULL_T2_model import build_model
from recore.inference import load_checkpoint,sliding_window_predict

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--volume',required=True,help='Preprocessed [H,W,D,4] .npy')
    p.add_argument('--mask',required=True,help='4 bits: [FLAIR,T1ce,T1,T2], e.g. 0101')
    p.add_argument('--checkpoint',required=True)
    p.add_argument('--output',default='prediction.npy')
    p.add_argument('--patch-size',type=int,default=128)
    p.add_argument('--base-ch',type=int,default=8)
    args=p.parse_args()
    if len(args.mask)!=4 or any(c not in '01' for c in args.mask) or args.mask=='0000':
        p.error('--mask must be 4 binary digits, with at least one 1')
    vol=np.load(args.volume,allow_pickle=False)
    if vol.ndim!=4 or vol.shape[-1]!=4:p.error('volume must have shape [H,W,D,4]')
    device='cuda' if torch.cuda.is_available() else 'cpu'
    model=build_model('RC_FULL_T2',base=args.base_ch).to(device)
    load_checkpoint(model,args.checkpoint,device=device,strict=True)
    model.eval()
    x=torch.from_numpy(np.ascontiguousarray(vol.transpose(3,0,1,2))).unsqueeze(0).float().to(device)
    mask=torch.tensor([[c=='1' for c in args.mask]],device=device)
    pred=sliding_window_predict(model,x,mask,patch_size=args.patch_size).argmax(1)[0]
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    np.save(args.output,pred.byte().cpu().numpy())
    print('Saved class IDs [0,1,2,3] to',args.output)

if __name__=='__main__':main()
