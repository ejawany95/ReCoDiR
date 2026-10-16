"""BraTS mmFormer-style .npy loader.

Preprocessing is NOT performed by this module. A case must already have:
    ROOT/vol/<case>_vol.npy  with [H,W,D,4] in FLAIR,T1ce,T1,T2 order
    ROOT/seg/<case>_seg.npy  with [H,W,D] mapped to 0,1,2,3
Split .txt: one case per line. Split .csv: a `case` column, optional `mask`.
"""
from __future__ import annotations
import ast
import csv
from pathlib import Path
import random
import numpy as np
import torch
from torch.utils.data import Dataset

MODALITIES = ('FLAIR', 'T1ce', 'T1', 'T2')
# Same evaluation order as original all-15 test program.
MASKS_15 = (
    (0,0,0,1),(0,1,0,0),(0,0,1,0),(1,0,0,0),
    (0,1,0,1),(0,1,1,0),(1,0,1,0),(0,0,1,1),(1,0,0,1),(1,1,0,0),
    (1,1,1,0),(1,0,1,1),(1,1,0,1),(0,1,1,1),(1,1,1,1),
)

def mask_name(bits):
    return '_'.join(MODALITIES[i].lower() for i, val in enumerate(bits) if val)

def parse_split(path):
    path=Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.suffix.lower()=='.csv':
        with path.open(newline='') as f:
            rows=list(csv.DictReader(f))
        if not rows or 'case' not in rows[0]:
            raise ValueError(f'{path}: expected a CSV with a case column')
        return [(r['case'].strip(), ast.literal_eval(r['mask']) if r.get('mask') else None) for r in rows]
    return [(line.strip(),None) for line in path.read_text().splitlines() if line.strip() and not line.startswith('#')]

def load_case(root,case):
    root=Path(root)
    vol=np.load(root/'vol'/f'{case}_vol.npy',allow_pickle=False)
    seg=np.load(root/'seg'/f'{case}_seg.npy',allow_pickle=False)
    if vol.ndim!=4 or vol.shape[-1]!=4:
        raise ValueError(f'{case}: volume must be [H,W,D,4], got {vol.shape}')
    if seg.shape!=vol.shape[:3]:
        raise ValueError(f'{case}: label {seg.shape} does not match {vol.shape[:3]}')
    if not np.isin(np.unique(seg),[0,1,2,3]).all():
        raise ValueError(f'{case}: segmentation labels must be remapped to 0,1,2,3')
    x=np.asarray(vol.transpose(3,0,1,2),dtype=np.float32)
    y=np.asarray(seg,dtype=np.int64)
    return x,y

def random_crop_pad(x,y,size):
    pads=[]
    for dim in x.shape[1:]:
        extra=max(0,size-dim)
        pads.append((extra//2,extra-extra//2))
    x=np.pad(x,((0,0),*pads),mode='constant')
    y=np.pad(y,tuple(pads),mode='constant')
    starts=[random.randint(0,d-size) for d in x.shape[1:]]
    slices=tuple(slice(s,s+size) for s in starts)
    return x[(slice(None),*slices)],y[slices]

class BratsNPY(Dataset):
    def __init__(self,root,split,train=False,crop_size=128,augment=True):
        self.root=Path(root)
        self.rows=parse_split(split)
        self.train,self.crop_size,self.augment=train,crop_size,augment
        if not self.rows: raise ValueError('Empty data split')

    def __len__(self):return len(self.rows)

    def __getitem__(self,index):
        case, fixed_mask=self.rows[index]
        x,y=load_case(self.root,case)
        if self.train:
            x,y=random_crop_pad(x,y,self.crop_size)
            if self.augment:
                # Lightweight standalone augmentation (not the original full protocol).
                for spatial in range(3):
                    if random.random()<0.5:
                        x=np.flip(x,axis=spatial+1)
                        y=np.flip(y,axis=spatial)
                if random.random()<0.5:
                    x=x*(1+random.uniform(-0.1,0.1))+random.uniform(-0.1,0.1)
            bits=MASKS_15[random.randrange(15)]
        else:
            bits=tuple(bool(t) for t in fixed_mask) if fixed_mask is not None else MASKS_15[-1]
        if len(bits)!=4 or not any(bits):
            raise ValueError(f'{case}: invalid modality mask {bits}')
        return (torch.from_numpy(np.ascontiguousarray(x)),
                torch.from_numpy(np.ascontiguousarray(y)),
                torch.tensor(bits,dtype=torch.bool),case)
