"""tavola senza riquadri: per ogni riga di sprite si cercano le macchie di disegno su fondo bianco"""
import numpy as np
from PIL import Image
from scipy import ndimage
def boxes2(path):
    im=np.array(Image.open(path).convert('RGB')).astype(float)
    H,W=im.shape[:2]; fg=im.min(2)<232
    lab,n=ndimage.label(ndimage.binary_closing(fg,iterations=3))
    obj=[]
    for i,s in enumerate(ndimage.find_objects(lab)):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
        if h>55*H/2200 and w>40*W/1660 and w<W/3: obj.append((s[1].start,s[0].start,s[1].stop,s[0].stop))
    obj.sort(key=lambda b:((b[1]+b[3])//2,b[0]))
    rows=[]
    for b in obj:
        cy=(b[1]+b[3])/2
        if rows and abs(cy-rows[-1][0])<H*.04: rows[-1][1].append(b)
        else: rows.append([cy,[b]])
    return [sorted(r[1]) for r in rows]

def sprites2(path):
    """numero del foglio (1..42) -> riquadro"""
    R=[r for r in boxes2(path) if len(r)>=8]
    assert [len(r) for r in R]==[8,8,8,8,10],[len(r) for r in R]
    flat=[b for r in R for b in r]
    return {i+1:b for i,b in enumerate(flat)}
