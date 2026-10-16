"""Single-forward-per-patch inference for any of 15 MRI subsets."""
from __future__ import annotations
import torch
import torch.nn.functional as F

@torch.inference_mode()
def sliding_window_predict(model,image,mask,patch_size=128,overlap=0.5):
    """image [1,4,H,W,D], mask [1,4]. Uniform overlapping patch average."""
    if image.ndim!=5 or image.shape[0]!=1 or image.shape[1]!=4:
        raise ValueError('Expected input shape [1,4,H,W,D]')
    if mask.shape!=(1,4) or not bool(mask.any()):
        raise ValueError('Expected nonempty availability mask [1,4]')
    if patch_size<16 or patch_size%16!=0:
        raise ValueError('patch_size must be a multiple of 16 (recommended: 128)')
    if not 0<=overlap<1: raise ValueError('overlap must be in [0,1)')
    original=image.shape[2:]
    pads=[max(patch_size-d,0) for d in original]
    x=F.pad(image,(0,pads[2],0,pads[1],0,pads[0]))
    spatial=x.shape[2:]
    stride=max(1,int(patch_size*(1-overlap)))
    def starts(dim):
        return sorted(set(list(range(0,dim-patch_size+1,stride))+[dim-patch_size]))
    scores=torch.zeros((1,4,*spatial),device=image.device,dtype=torch.float32)
    counts=torch.zeros((1,1,*spatial),device=image.device,dtype=torch.float32)
    for h in starts(spatial[0]):
        for w in starts(spatial[1]):
            for d in starts(spatial[2]):
                region=(slice(h,h+patch_size),slice(w,w+patch_size),slice(d,d+patch_size))
                probs=model(x[(slice(None),slice(None),*region)],mask)
                if isinstance(probs,(tuple,list)): probs=probs[0]
                scores[(slice(None),slice(None),*region)]+=probs.float()
                counts[(slice(None),slice(None),*region)]+=1
    scores=scores/counts.clamp_min(1)
    return scores[:,:,:original[0],:original[1],:original[2]]

def load_checkpoint(model,path,device='cpu',strict=True):
    """Load the historical state_dict format without changing key names."""
    # Only load checkpoints from trusted sources; PyTorch pickle can execute code.
    state=torch.load(path,map_location=device,weights_only=False)
    if isinstance(state,dict) and state.get('ablation') not in (None,'RC_FULL_T2'):
        raise ValueError('Checkpoint was trained with another ReCoRe variant')
    params=state['state_dict'] if isinstance(state,dict) and 'state_dict' in state else state
    model.load_state_dict(params,strict=strict)
    return state
