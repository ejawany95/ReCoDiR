"""Standalone, explicitly specified probability-based CE + soft Dice.

The original runs called project-local `utils.criterions` functions that have
not been recovered in this release. Retraining equivalence is not
established until the original criterion implementations are compared.
"""
import torch
import torch.nn.functional as F

def segment_loss(prob, target, ncls=4):
    p=prob.float().clamp_min(1e-7)
    p=p/p.sum(dim=1,keepdim=True).clamp_min(1e-7)
    if target.ndim==5 and target.shape[1]==ncls:
        t=target.float()
    else:
        if target.ndim==5 and target.shape[1]==1:target=target[:,0]
        if target.ndim!=4:raise ValueError('Expected class IDs [B,H,W,D]')
        t=F.one_hot(target.long(),num_classes=ncls).movedim(-1,1).float()
    ce=-(t*p.log()).sum(1).mean()
    dims=(0,2,3,4)
    inter=(p*t).sum(dims)
    denominator=p.sum(dims)+t.sum(dims)
    dice=1-((2*inter+1e-5)/(denominator+1e-5)).mean()
    return ce,dice
