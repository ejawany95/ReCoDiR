#!/usr/bin/env python3
"""Self-contained training entry point for ReCoRe RC_FULL_T2.

IMPORTANT: the historical runs used external `utils.criterions` and
`data.transforms` from the original research workspace. This standalone
reimplementation keeps the *exact model* and P3/P4 loss structure, but its
main CE/Dice and spatial augmentation may differ from the original protocol.
"""
from __future__ import annotations
import argparse
from contextlib import nullcontext
from pathlib import Path
import json
import random
import time
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from Model.RECORE_FULL_T2_model import build_model
from recore.data import BratsNPY
from recore.losses import segment_loss
from recore.inference import sliding_window_predict,load_checkpoint
from recore.metrics import dice_regions


def set_seed(seed):
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    if torch.cuda.is_available():torch.cuda.manual_seed_all(seed)


def p3_p4_loss(model,aux,mask,y,latent_weight,ds_weight,precision):
    """Follows the original T2 marginal-weighted P3/P4 auxiliary objectives."""
    zero=aux['observed4'].new_zeros(()).float()
    latent=zero
    target=aux.get('targets')
    if latent_weight>0 and target is not None and bool(target['valid'].any()):
        terms=[]
        for sc in (4,5):
            z=aux[f'observed{sc}'].detach()
            zlat,_=getattr(model,f'p3_x{sc}')(z,mask)
            tgt=target[f'target{sc}'].detach()
            err=F.smooth_l1_loss(zlat.float(),tgt.float(),reduction='none').mean(dim=1,keepdim=True)
            rms=tgt.float().square().mean(dim=(1,2,3,4),keepdim=True).sqrt().clamp_min(0.1)
            err=err/rms
            g=F.adaptive_avg_pool3d(target['gain'].float(),output_size=err.shape[2:])
            g=g/g.amax(dim=(2,3,4),keepdim=True).clamp_min(1e-6)
            w=1+g
            err=(w*err).mean(dim=(1,2,3,4))/w.mean(dim=(1,2,3,4))
            terms.append(err[target['valid']].mean())
        latent=torch.stack(terms).mean()
    ds=zero
    if ds_weight>0:
        losses=[]
        for sc in (3,2):
            p=aux[f'probs{sc}'].float()
            gt=F.interpolate(y.float().unsqueeze(1),size=p.shape[2:],mode='nearest').squeeze(1).long()
            ce,di=segment_loss(p,gt,4)
            losses.append(ce+di)
        ds=torch.stack(losses).mean()
    return latent,ds

@torch.no_grad()
def validate(model,loader,device,patch_size):
    model.eval()
    values=[]
    for x,y,mask,_ in loader:
        x=x.to(device);mask=mask.to(device)
        pred=sliding_window_predict(model,x,mask,patch_size).argmax(1)[0].cpu().numpy()
        score=dice_regions(pred,y[0].numpy())
        values.append([score[k] for k in ('WT','TC','ET')])
    return np.mean(values,axis=0).tolist() if values else [float('nan')]*3


def parse_args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--datapath',required=True,help='Root with vol/ and seg/ directories')
    p.add_argument('--train-file',required=True,help='case IDs, one per line')
    p.add_argument('--val-file',help='case,mask CSV; omit to skip validation')
    p.add_argument('--savepath',required=True)
    p.add_argument('--resume',help='Trusted model_last.pth to resume')
    p.add_argument('--seed',type=int,default=1000)
    p.add_argument('--num-epochs',type=int,default=1000)
    p.add_argument('--iter-per-epoch',type=int,default=150)
    p.add_argument('--batch-size',type=int,default=1)
    p.add_argument('--base-ch',type=int,default=8)
    p.add_argument('--lr',type=float,default=2e-4)
    p.add_argument('--weight-decay',type=float,default=1e-4)
    p.add_argument('--num-workers',type=int,default=2)
    p.add_argument('--crop-size',type=int,default=128)
    p.add_argument('--precision',choices=('bf16','fp32'),default='bf16')
    p.add_argument('--latent-weight',type=float,default=0.05)
    p.add_argument('--ds-weight',type=float,default=0.1)
    p.add_argument('--clip-grad',type=float,default=1.0)
    p.add_argument('--val-interval',type=int,default=25)
    p.add_argument('--save-last-interval',type=int,default=5)
    p.add_argument('--log-interval',type=int,default=50)
    p.add_argument('--no-augmentation',action='store_true')
    return p.parse_args()


def main():
    args=parse_args();set_seed(args.seed)
    if args.batch_size!=1:raise ValueError('Published protocol uses batch size 1')
    if args.crop_size%16:raise ValueError('crop-size must be divisible by 16')
    device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    if args.precision=='bf16' and device.type=='cuda' and not torch.cuda.is_bf16_supported():
        raise RuntimeError('GPU lacks BF16; select --precision fp32')
    use_bf16=device.type=='cuda' and args.precision=='bf16'
    out=Path(args.savepath);out.mkdir(parents=True,exist_ok=True)
    (out/'config.json').write_text(json.dumps(vars(args),indent=2))
    model=build_model('RC_FULL_T2',base=args.base_ch,num_cls=4).to(device)
    optim=torch.optim.Adam(model.parameters(),lr=args.lr,weight_decay=args.weight_decay,
                           betas=(0.9,0.999),eps=1e-8,amsgrad=True)
    train=BratsNPY(args.datapath,args.train_file,train=True,crop_size=args.crop_size,
                   augment=not args.no_augmentation)
    tr=DataLoader(train,batch_size=args.batch_size,shuffle=True,num_workers=args.num_workers,
                  pin_memory=device.type=='cuda')
    va=DataLoader(BratsNPY(args.datapath,args.val_file),batch_size=1,shuffle=False,num_workers=0) if args.val_file else None
    first,best=0,-1.0
    if args.resume:
        ck=load_checkpoint(model,args.resume,device=device)
        if ck.get('seed')!=args.seed:raise ValueError('Resume checkpoint seed differs')
        optim.load_state_dict(ck['optim_dict']);first=int(ck['epoch'])+1
        best=float(ck.get('val_Dice_best',-1))
    print('Variant=RC_FULL_T2, params=',sum(p.numel() for p in model.parameters()),'device=',device,flush=True)
    it=iter(tr)
    n=args.iter_per_epoch if args.iter_per_epoch>0 else len(tr)
    for ep in range(first,args.num_epochs):
        model.train();t0=time.time()
        lr=args.lr*(max(0,1-ep/args.num_epochs)**0.9)
        for pg in optim.param_groups:pg['lr']=lr
        for step in range(n):
            try: x,y,mask,_=next(it)
            except StopIteration:it=iter(tr);x,y,mask,_=next(it)
            x=x.to(device,non_blocking=True).float()
            y=y.to(device,non_blocking=True)
            mask=mask.to(device,non_blocking=True)
            optim.zero_grad(set_to_none=True)
            context=torch.autocast('cuda',dtype=torch.bfloat16) if use_bf16 else nullcontext()
            with context:
                prob,aux=model(x,mask,return_aux=True,compute_targets=args.latent_weight>0,target_y=y)
            ce,di=segment_loss(prob,y,4)
            latent,ds=p3_p4_loss(model,aux,mask,y,args.latent_weight,args.ds_weight,args.precision)
            loss=ce+di+args.latent_weight*latent+args.ds_weight*ds
            if not bool(torch.isfinite(loss).all()):raise FloatingPointError('Nonfinite loss')
            loss.backward()
            for pname,param in model.named_parameters():
                if param.grad is not None and not bool(torch.isfinite(param.grad).all()):
                    raise FloatingPointError(f'Nonfinite gradient: {pname}')
            torch.nn.utils.clip_grad_norm_(model.parameters(),args.clip_grad,error_if_nonfinite=True)
            optim.step()
            if step==0 or (step+1)%args.log_interval==0:
                print(f'ep={ep+1}/{args.num_epochs} iter={step+1}/{n} mask={mask[0].int().tolist()} '
                      f'CE={ce.item():.4f} Dice={di.item():.4f} P3={latent.item():.4f} '
                      f'P4={ds.item():.4f} loss={loss.item():.4f}',flush=True)
        improved=False
        if va is not None and args.val_interval>0 and ((ep+1)%args.val_interval==0 or ep+1==args.num_epochs):
            scores=validate(model,va,device,args.crop_size)
            mean=float(np.mean(scores))
            improved=mean>best;best=max(best,mean)
            print(f'val ep={ep+1} WT={scores[0]:.4f} TC={scores[1]:.4f} ET={scores[2]:.4f} best={best:.4f}',flush=True)
        print(f'epoch_time={time.time()-t0:.1f}s',flush=True)
        if improved or (ep+1)%args.save_last_interval==0 or ep+1==args.num_epochs:
            ck={'epoch':ep,'state_dict':model.state_dict(),'optim_dict':optim.state_dict(),
                'val_Dice_best':best,'ablation':'RC_FULL_T2','seed':args.seed,
                'base_ch':args.base_ch,'num_cls':4,'config':vars(args)}
            if improved:torch.save(ck,out/'model_best.pth')
            if (ep+1)%args.save_last_interval==0 or ep+1==args.num_epochs:
                torch.save(ck,out/'model_last.pth')
    print('Complete',flush=True)

if __name__=='__main__':main()
