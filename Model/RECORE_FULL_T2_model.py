# coding: utf-8
"""ReCoRe: brain tumor segmentation with missing MRI modalities.

Four residual modality encoders, relational fusion at x4/x5, latent
compensation, and entropy-guided decoder refinement.
Modalities: FLAIR, T1ce, T1, T2. Input shape: [B, 4, H, W, D].
"""
from __future__ import annotations
import torch
from torch import nn
from torch.nn import functional as F
NUM_MODALITIES = 4
MODALITY_NAMES = ("FLAIR", "T1ce", "T1", "T2")
PAIRS = ((0,1),(0,2),(0,3),(1,2),(1,3),(2,3))

def masked_mean_stack(s: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """s [B,4,C,h,w,d], mask [B,4] -> [B,C,h,w,d]."""
    v = mask.bool()[:, :, None, None, None, None].to(s.dtype)
    return (s * v).sum(dim=1) / v.sum(dim=1).clamp_min(1.0)


# Residual encoder and decoder backbone.
class ResBlock(nn.Module):
    def __init__(self, cin: int, cout: int):
        super().__init__()
        self.c1 = nn.Conv3d(cin, cout, 3, padding=1, bias=False)
        self.n1 = nn.InstanceNorm3d(cout, affine=True)
        self.c2 = nn.Conv3d(cout, cout, 3, padding=1, bias=False)
        self.n2 = nn.InstanceNorm3d(cout, affine=True)
        self.skip = (nn.Identity() if cin == cout else nn.Sequential(
            nn.Conv3d(cin, cout, 1, bias=False), nn.InstanceNorm3d(cout, affine=True)))
        self.act = nn.LeakyReLU(0.01, inplace=True)

    def forward(self, x):
        y = self.act(self.n1(self.c1(x)))
        y = self.n2(self.c2(y))
        return self.act(y + self.skip(x))


class Encoder(nn.Module):
    def __init__(self, base: int = 8):
        super().__init__()
        self.pool = nn.MaxPool3d(2)
        self.e1 = ResBlock(1, base)
        self.e2 = ResBlock(base, base * 2)
        self.e3 = ResBlock(base * 2, base * 4)
        self.e4 = ResBlock(base * 4, base * 8)
        self.e5 = ResBlock(base * 8, base * 16)

    def forward(self, x):
        x1 = self.e1(x)
        x2 = self.e2(self.pool(x1))
        x3 = self.e3(self.pool(x2))
        x4 = self.e4(self.pool(x3))
        x5 = self.e5(self.pool(x4))
        return x1, x2, x3, x4, x5


class EncoderStack(nn.Module):
    def __init__(self, base: int = 8):
        super().__init__()
        self.encoders = nn.ModuleList([Encoder(base) for _ in range(NUM_MODALITIES)])

    def forward(self, x):
        if x.ndim != 5 or x.size(1) != 4:
            raise ValueError(f"Expected [B,4,H,W,D], got {tuple(x.shape)}")
        per_mod = [self.encoders[m](x[:, m:m + 1]) for m in range(4)]
        return tuple(torch.stack([per_mod[m][l] for m in range(4)], dim=1)
                     for l in range(5))


class Decoder(nn.Module):
    def __init__(self, num_cls: int = 4, base: int = 8):
        super().__init__()
        c1, c2, c3, c4, c5 = base, base * 2, base * 4, base * 8, base * 16
        self.up = nn.Upsample(scale_factor=2, mode="trilinear", align_corners=False)
        self.d4 = ResBlock(c5 + c4, c4)
        self.d3 = ResBlock(c4 + c3, c3)
        self.d2 = ResBlock(c3 + c2, c2)
        self.d1 = ResBlock(c2 + c1, c1)
        self.head = nn.Conv3d(c1, num_cls, 1)

    def _up_to(self, x, ref):
        x = self.up(x)
        if x.shape[2:] != ref.shape[2:]:
            x = F.interpolate(x, size=ref.shape[2:], mode="trilinear", align_corners=False)
        return x

    def forward(self, x1, x2, x3, x4, x5, return_debug: bool = False):
        d4 = self.d4(torch.cat([self._up_to(x5, x4), x4], dim=1))
        d3 = self.d3(torch.cat([self._up_to(d4, x3), x3], dim=1))
        d2 = self.d2(torch.cat([self._up_to(d3, x2), x2], dim=1))
        d1 = self.d1(torch.cat([self._up_to(d2, x1), x1], dim=1))
        logits = self.head(d1)
        probs = torch.softmax(logits, dim=1)
        if return_debug:
            return probs, {"d4": d4, "d3": d3, "d2": d2, "d1": d1, "final_logits": logits}
        return probs



class TRCFScale(nn.Module):
    def __init__(self, channels):
        super().__init__()
        c=channels
        self.channels=c
        self.compare=nn.Sequential(nn.Conv3d(c,c,1,bias=False),
                                   nn.InstanceNorm3d(c,affine=True),
                                   nn.LeakyReLU(.01,inplace=True))
        # Pair product and |difference| in a SHARED comparison space.
        self.relation=nn.Sequential(nn.Conv3d(2*c,c,1,bias=False),
                                    nn.InstanceNorm3d(c,affine=True),
                                    nn.LeakyReLU(.01,inplace=True),
                                    nn.Conv3d(c,c,1,bias=True))
        # Conditional innovations: original evidence + others + abs discrepancy + product.
        self.innov_transform=nn.ModuleList([
            nn.Sequential(nn.Conv3d(4*c,c,1,bias=False),
                          nn.InstanceNorm3d(c,affine=True),
                          nn.LeakyReLU(.01,inplace=True),
                          nn.Conv3d(c,c,1,bias=True)) for _ in range(4)])
        # Region-conditioned modality weights for WT, TC, and ET.
        self.utility_head=nn.ModuleList([nn.Conv3d(c,3,1) for _ in range(4)])
        self.region_merge=nn.Conv3d(3*c,c,1,bias=True)
        self.fusion=nn.Conv3d(3*c,c,1,bias=True)
        # Near-identity B with SMALL but nonzero Common/Specific fusion weights.
        # Crucially: both relational branches receive task gradients at step 1.
        with torch.no_grad():
            nn.init.kaiming_normal_(self.fusion.weight)
            self.fusion.weight.mul_(0.01)
            idx=torch.arange(c)
            self.fusion.weight[idx,idx,0,0,0]+=1.0
            self.fusion.bias.zero_()

    def forward(self,stack,mask,baseline,return_debug=False,
                zero_common=False,zero_specific=False):
        # stack [B,4,C,h,w,d], mask [B,4] bool.
        batch,_,c,h,w,d=stack.shape
        active=mask.sum(1)>1
        zeros=torch.zeros_like(baseline)
        if not bool(active.any()):
            if not return_debug:return baseline
            return baseline,dict(common=zeros.detach(),specific=zeros.detach(),
                                 baseline=baseline.detach(),fused=baseline.detach(),
                                 utility_logits=None,utility_inputs=None,utility_uniform_dev=zeros.new_zeros(()),
                                 fusion_common_w=self.fusion.weight[:,c:2*c].abs().mean().detach(),
                                 fusion_specific_w=self.fusion.weight[:,2*c:].abs().mean().detach())
        # Skip absent 3D convolutions for batch=1 (the intended training setting).
        present=(mask[0].nonzero(as_tuple=False).flatten().tolist()
                 if batch==1 else list(range(4)))
        present_set=set(present)
        z={m:self.compare(stack[:,m]) for m in present}
        cpairs=[(m,n) for m,n in PAIRS if m in present_set and n in present_set]
        pair_sum=zeros
        pair_count=zeros.new_zeros((batch,1,1,1,1))
        for m,n in cpairs:
            valid=(mask[:,m]&mask[:,n]).to(stack.dtype).view(batch,1,1,1,1)
            relation=torch.cat((z[m]*z[n],(z[m]-z[n]).abs()),dim=1)
            pair_sum=pair_sum+valid*self.relation(relation)
            pair_count=pair_count+valid
        common=pair_sum/pair_count.clamp_min(1)
        if zero_common:common=torch.zeros_like(common)
        # Each available modality is compared against *the others*, not B itself.
        innovations=[]
        logits=[]
        for m in range(4):
            if m in present_set:
                vm=mask[:,m].to(stack.dtype).view(batch,1,1,1,1)
                n_other=(mask.sum(1).to(stack.dtype)-mask[:,m].to(stack.dtype)).clamp_min(1)
                peers=(stack*mask[:,:,None,None,None,None].to(stack.dtype)).sum(1)-stack[:,m]*vm
                peers=peers/n_other[:,None,None,None,None]
                other_z=self.compare(peers)  # common projection applied to leave-one-out context
                zm=z[m]
                four=torch.cat([zm,other_z,(zm-other_z).abs(),zm*other_z],dim=1)
                u=self.innov_transform[m](four)
                score=self.utility_head[m](u)  # [B,3,h,w,d]: WT,TC,ET utility logits
                innovations.append(u)
                logits.append(score)
            else:
                innovations.append(zeros)
                logits.append(zeros.new_full((batch,3,h,w,d),-1e4))
        utility_inputs=innovations
        utility_logits=torch.stack(logits,dim=1)   # [B,4,3,h,w,d]
        # Softmax over present modalities separately for WT,TC,ET.
        utility_logits=utility_logits.masked_fill(~mask[:,:,None,None,None,None],-1e4)
        weights=torch.softmax(utility_logits.float(),dim=1).to(stack.dtype)
        region_features=[]
        for r in range(3):
            region_features.append(sum(weights[:,m,r:r+1]*innovations[m] for m in range(4)))
        specific=self.region_merge(torch.cat(region_features,dim=1))
        present_w=weights*mask[:,:,None,None,None,None].to(weights.dtype)
        expected=mask.to(weights.dtype)/mask.sum(1,keepdim=True).clamp_min(1)
        uniform_dev=((present_w-expected[:,:,None,None,None,None]).abs()*
                     mask[:,:,None,None,None,None]).sum()/(
                     mask.sum()*3*h*w*d).clamp_min(1)
        if zero_specific:specific=torch.zeros_like(specific)
        fused=self.fusion(torch.cat([baseline,common,specific],dim=1))
        output=torch.where(active[:,None,None,None,None],fused,baseline)
        if not return_debug:return output
        diagnostics=dict(baseline=baseline.detach(),common=common.detach(),
                         specific=specific.detach(),fused=output.detach(),
                         utility_logits=utility_logits,utility_inputs=utility_inputs,
                         utility_uniform_dev=uniform_dev.detach(),
                         fusion_common_w=self.fusion.weight[:,c:2*c].abs().mean().detach(),
                         fusion_specific_w=self.fusion.weight[:,2*c:].abs().mean().detach())
        return output,diagnostics

class TRCFNet(nn.Module):
    def __init__(self,num_cls=4,base=8):
        super().__init__()
        self.encoder_stack=EncoderStack(base)
        self.decoder=Decoder(num_cls=num_cls,base=base)
        # Prevent P2 initialization from changing P1/decoder initial RNG state.
        with torch.random.fork_rng(devices=[]):
            self.p2_x4=TRCFScale(base*8)
            self.p2_x5=TRCFScale(base*16)

    def encode_modalities(self,x):
        return self.encoder_stack(x)

    def forward_from_stacks(self,stacks,mask,return_debug=False,
                            zero_common=False,zero_specific=False):
        if mask.ndim==1:mask=mask.unsqueeze(0)
        mask=mask.to(device=stacks[0].device,dtype=torch.bool)
        if mask.shape!=(stacks[0].shape[0],4) or not bool(mask.any(1).all()):
            raise ValueError('Mask must be [B,4], with at least one available modality')
        f1,f2,f3=(masked_mean_stack(stacks[i],mask) for i in range(3))
        b4,b5=masked_mean_stack(stacks[3],mask),masked_mean_stack(stacks[4],mask)
        if return_debug:
            f4,d4=self.p2_x4(stacks[3],mask,b4,True,zero_common,zero_specific)
            f5,d5=self.p2_x5(stacks[4],mask,b5,True,zero_common,zero_specific)
            p=self.decoder(f1,f2,f3,f4,f5)
            return p,{'x4':d4,'x5':d5}
        f4=self.p2_x4(stacks[3],mask,b4,False,zero_common,zero_specific)
        f5=self.p2_x5(stacks[4],mask,b5,False,zero_common,zero_specific)
        return self.decoder(f1,f2,f3,f4,f5)

    def forward(self,x,mask,return_debug=False,zero_common=False,zero_specific=False):
        if x.ndim!=5 or x.shape[1]!=4:
            raise ValueError('Expected MRI [B,4,H,W,D]')
        return self.forward_from_stacks(self.encode_modalities(x),mask,
                                        return_debug,zero_common,zero_specific)

# ===============================================================
# Full ReCoRe: P3 (JEPA-like concat), P4 (entropy refinement)
# Independent within this file: no imports from other Model files.
# ===============================================================
import math


def _init_concat_identity(conv, channels):
    with torch.no_grad():
        conv.weight.zero_()
        conv.bias.zero_()
        ix=torch.arange(channels)
        conv.weight[ix,ix,0,0,0]=1.0
        # Non-zero predicted branch ensures gradient to the JEPA predictor at step 1.
        conv.weight[:,channels:].normal_(0,1e-3)


class ConcatLatentPredictor(nn.Module):
    def __init__(self,channels):
        super().__init__()
        e=max(8,channels//4)
        self.mask_net=nn.Sequential(nn.Linear(4,e),nn.GELU(),nn.Linear(e,e))
        self.in_conv=nn.Conv3d(channels+e,channels,1,bias=False)
        self.norm=nn.GroupNorm(8,channels)
        self.mid=nn.Conv3d(channels,channels,3,padding=1,bias=False)
        self.norm2=nn.GroupNorm(8,channels)
        self.predict=nn.Conv3d(channels,channels,1)
        self.fuse=nn.Conv3d(2*channels,channels,1)
        _init_concat_identity(self.fuse,channels)

    def forward(self,observed,mask):
        missing=(~mask).to(observed.dtype)
        code=self.mask_net(missing)
        code=code.view(code.shape[0],-1,1,1,1).expand(-1,-1,*observed.shape[2:])
        h=F.gelu(self.norm(self.in_conv(torch.cat([observed,code],dim=1))))
        h=F.gelu(self.norm2(self.mid(h)))
        predicted_missing=self.predict(h)
        candidate=self.fuse(torch.cat([observed,predicted_missing],dim=1))
        need=(~mask).any(1).view(-1,1,1,1,1)
        return torch.where(need,candidate,observed),predicted_missing


class EntropyRefinement(nn.Module):
    def __init__(self,channels):
        super().__init__()
        hidden=max(8,channels//2)
        self.conv=nn.Conv3d(channels,hidden,3,padding=1,bias=False)
        self.norm=nn.GroupNorm(8,hidden)
        self.out=nn.Conv3d(hidden,channels,3,padding=1)
        nn.init.zeros_(self.out.weight)
        nn.init.zeros_(self.out.bias)

    def forward(self,x,entropy):
        return x+entropy.detach()*self.out(F.gelu(self.norm(self.conv(x))))


class RefinedDecoder(Decoder):
    def __init__(self,num_cls=4,base=8):
        super().__init__(num_cls=num_cls,base=base)
        self.head3=nn.Conv3d(base*4,num_cls,1)
        self.head2=nn.Conv3d(base*2,num_cls,1)
        self.refine3=EntropyRefinement(base*4)
        self.refine2=EntropyRefinement(base*2)

    @staticmethod
    def entropy(logits):
        p=torch.softmax(logits.float(),dim=1)
        return (-(p*p.clamp_min(1e-7).log()).sum(1,keepdim=True)/math.log(logits.shape[1])).clamp(0,1).detach()

    def forward(self,x1,x2,x3,x4,x5,return_aux=False):
        d4=self.d4(torch.cat([self._up_to(x5,x4),x4],dim=1))
        d3pre=self.d3(torch.cat([self._up_to(d4,x3),x3],dim=1))
        l3=self.head3(d3pre)
        d3=self.refine3(d3pre,self.entropy(l3))
        d2pre=self.d2(torch.cat([self._up_to(d3,x2),x2],dim=1))
        l2=self.head2(d2pre)
        d2=self.refine2(d2pre,self.entropy(l2))
        d1=self.d1(torch.cat([self._up_to(d2,x1),x1],dim=1))
        out=torch.softmax(self.head(d1),dim=1)
        if not return_aux:return out
        return out,dict(probs3=torch.softmax(l3.float(),1),probs2=torch.softmax(l2.float(),1))

    def forward_raw(self,*features):
        # P2-only probabilities for training-time counterfactual targets.
        return Decoder.forward(self,*features)


class ReCoReFullT(nn.Module):
    """ReCoRe with relational fusion, latent compensation, and decoder refinement.

    P3 and P4 are identical across Full-T1/T2/T3/T4. Full-T3 ALSO
    enables training-only available-modality utility supervision for P2.
    """
    VARIANT='RC_FULL_T2'
    def __init__(self,base=8,num_cls=4):
        super().__init__()
        self.ablation=self.VARIANT
        self.use_p3=True
        self.use_marginal=True
        self.use_p4=True
        self.use_utility=self.VARIANT=='RC_FULL_T3'
        self.p2=TRCFNet(num_cls=num_cls,base=base)
        # Initialize P4 auxiliary heads without modifying P1/P2 initialization.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(104729)
            refined=RefinedDecoder(num_cls=num_cls,base=base)
            refined.load_state_dict(self.p2.decoder.state_dict(),strict=False)
            self.p2.decoder=refined
        # Same P3 predictor initialization across all four alternatives.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(130363)
            self.p3_x4=ConcatLatentPredictor(base*8)
            self.p3_x5=ConcatLatentPredictor(base*16)

    @staticmethod
    def regions(probs):
        p=probs.float()
        return torch.stack((1-p[:,0],p[:,1]+p[:,3],p[:,3]),dim=1)

    @staticmethod
    def target_regions(y):
        if y.ndim==5 and y.shape[1]==1:y=y[:,0]
        elif y.ndim==5 and y.shape[1]>1:y=y.argmax(1)
        if y.ndim!=4:raise ValueError('Expected segmentation class IDs or one-hot')
        return torch.stack(((y>0).float(),((y==1)|(y==3)).float(),(y==3).float()),dim=1)

    def fuse_cached(self,stacks,mask,return_p2_debug=False):
        f1,f2,f3=(masked_mean_stack(stacks[i],mask) for i in range(3))
        b4,b5=masked_mean_stack(stacks[3],mask),masked_mean_stack(stacks[4],mask)
        if return_p2_debug:
            z4,dbg4=self.p2.p2_x4(stacks[3],mask,b4,return_debug=True)
            z5,dbg5=self.p2.p2_x5(stacks[4],mask,b5,return_debug=True)
            return (f1,f2,f3,z4,z5),{'x4':dbg4,'x5':dbg5}
        z4=self.p2.p2_x4(stacks[3],mask,b4)
        z5=self.p2.p2_x5(stacks[4],mask,b5)
        return (f1,f2,f3,z4,z5)

    def _raw_decoder(self,features):
        return self.p2.decoder.forward_raw(*features)

    def train_targets(self,stacks,mask,labels):
        with torch.no_grad():
            missing=(~mask)
            valid=missing.any(dim=1)
            if not bool(valid.any()):return None
            possible=missing.float().clone()
            possible[~valid,0]=1
            chosen=torch.multinomial(possible,1).flatten()
            richer=mask.clone()
            richer[torch.arange(mask.shape[0],device=mask.device),chosen]=True
            detached=tuple(f.detach() for f in stacks)
            observed=self.fuse_cached(detached,mask)
            target=self.fuse_cached(detached,richer)
            p_obs=self.regions(self._raw_decoder(observed))
            p_richer=self.regions(self._raw_decoder(target))
            target_y=self.target_regions(labels)
            gain=((p_obs-target_y).abs()-(p_richer-target_y).abs()).clamp(0,1).mean(dim=1,keepdim=True)
            return dict(target4=target[3].detach(),target5=target[4].detach(),
                        gain=gain.detach(),valid=valid.detach(),richer_mask=richer)

    def p2_utility_target(self,stacks,mask,labels,dbg,main_features):
        """Auxiliary P2 utility loss. Reuse encoded features; target is based
        on P2-only predictions with and without one available modality.
        Aux gradients go ONLY into P2 utility heads via detached innovations.
        Full-T1/T2/T4 do not have this objective.
        """
        if not self.use_utility:
            return main_features[3].new_zeros(()).float(),None,None
        if mask.shape[0]!=1:raise ValueError('Full-T3 utility loss requires batch_size=1')
        ids=mask[0].nonzero(as_tuple=False).flatten().tolist()
        if len(ids)<2:return main_features[3].new_zeros(()).float(),None,None
        chosen=ids[int(torch.randint(len(ids),(1,),device=mask.device))]
        smaller=mask.clone();smaller[:,chosen]=False
        with torch.no_grad():
            det=tuple(t.detach() for t in stacks)
            prob_with=self.regions(self._raw_decoder(self.fuse_cached(det,mask)))
            prob_without=self.regions(self._raw_decoder(self.fuse_cached(det,smaller)))
            gain=( (prob_without-self.target_regions(labels)).abs()
                  -(prob_with-self.target_regions(labels)).abs() ).clamp(0,1).detach()
        terms=[];positive=[]
        for level in ('x4','x5'):
            obj=self.p2.p2_x4 if level=='x4' else self.p2.p2_x5
            inputs=dbg[level]['utility_inputs'][chosen].detach()
            q=obj.utility_head[chosen](inputs).float().sigmoid()
            target=F.adaptive_avg_pool3d(gain.float(),inputs.shape[2:]).detach()
            # Balanced objective, skip regions with no positive gain target.
            reg=[]
            for r in range(3):
                pos=target[:,r]>1e-6
                if not bool(pos.any()):continue
                neg=~pos
                lp=F.smooth_l1_loss(q[:,r][pos],target[:,r][pos])
                ln=F.smooth_l1_loss(q[:,r][neg],target[:,r][neg]) if bool(neg.any()) else lp
                reg.append(0.5*(lp+ln))
            terms.append(torch.stack(reg).mean() if reg else q.sum()*0)
            positive.append(float((target>1e-6).float().mean()))
        return torch.stack(terms).mean(),chosen,sum(positive)/len(positive)

    def forward(self,x,mask,return_aux=False,compute_targets=False,target_y=None,return_p2_debug=False):
        if mask.ndim==1:mask=mask.unsqueeze(0)
        mask=mask.to(device=x.device,dtype=torch.bool)
        if x.ndim!=5 or x.shape[1]!=4 or mask.shape!=(x.shape[0],4) or not bool(mask.any(dim=1).all()):
            raise ValueError('Expected [B,4,D,H,W] MRI + nonempty availability mask [B,4]')
        if compute_targets and (not self.training or target_y is None):
            raise ValueError('Training-only targets need model.train() and target_y')
        stacks=self.p2.encode_modalities(x)
        need_dbg=return_p2_debug or (self.use_utility and self.training and return_aux and target_y is not None)
        if need_dbg:
            features,dbg=self.fuse_cached(stacks,mask,return_p2_debug=True)
        else:
            features=self.fuse_cached(stacks,mask)
            dbg=None
        f1,f2,f3,z4,z5=features
        z4c,h4=self.p3_x4(z4,mask)
        z5c,h5=self.p3_x5(z5,mask)
        if return_aux:
            p,aux=self.p2.decoder(f1,f2,f3,z4c,z5c,return_aux=True)
        else:
            p=self.p2.decoder(f1,f2,f3,z4c,z5c)
            aux={}
        if self.training:
            p=p.float().clamp_min(1e-7)
            p=p/p.sum(dim=1,keepdim=True)
        if not (return_aux or compute_targets):return p
        aux.update(dict(observed4=z4,observed5=z5,fused4=z4c,fused5=z5c,
                        candidate4=h4,candidate5=h5))
        if dbg is not None:aux['p2_diag']=dbg
        if compute_targets:aux['targets']=self.train_targets(stacks,mask,target_y)
        if self.use_utility and self.training and return_aux and target_y is not None:
            aux['p2_utility'],aux['utility_chosen'],aux['utility_positive']=self.p2_utility_target(stacks,mask,target_y,dbg,features)
        return p,aux


def build_model(ablation='RC_FULL_T2',base=8,num_cls=4,**kwargs):
    if not isinstance(ablation,str):
        # Accept an argparse.Namespace from existing all-15-mask tester.
        opts=ablation
        ablation=getattr(opts,'ablation',None)
        base=getattr(opts,'base_ch',base)
        num_cls=getattr(opts,'num_cls',num_cls)
    if ablation!='RC_FULL_T2':
        raise ValueError(f'This standalone file implements RC_FULL_T2 only, got {ablation}')
    return ReCoReFullT(base=base,num_cls=num_cls)
