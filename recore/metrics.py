"""Region-level Dice for BraTS remapped class IDs: background, NCR/NET, ED, ET."""
import numpy as np
REGIONS=('WT','TC','ET')

def dice_regions(pred,true):
    pred=np.asarray(pred)
    true=np.asarray(true)
    if pred.shape!=true.shape:raise ValueError('Prediction/GT shape mismatch')
    region_masks=((pred>0,true>0),
                  (np.logical_or(pred==1,pred==3),np.logical_or(true==1,true==3)),
                  (pred==3,true==3))
    out={}
    for name,(p,t) in zip(REGIONS,region_masks):
        total=int(p.sum())+int(t.sum())
        out[name]=2*int(np.logical_and(p,t).sum())/total if total else 1.0
    out['AVG3']=float(np.mean(list(out.values())))
    return out
