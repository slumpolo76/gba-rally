"""Trova le cornici delle singole immagini nei fogli dell'utente."""
from PIL import Image
import numpy as np
from scipy import ndimage
def boxes(path):
    a=np.array(Image.open(path).convert('L'))<215
    lab,k=ndimage.label(a); out=[]
    for i,s in enumerate(ndimage.find_objects(lab)):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
        if w>60 and h>50:
            m=lab[s]==i+1
            if m[:4].any(0).mean()>.9 and m[-4:].any(0).mean()>.9 and m[:,:4].any(1).mean()>.9:
                out.append((s[1].start,s[0].start,s[1].stop,s[0].stop))
    out.sort(key=lambda b:(round(b[1]/40),b[0]))
    return out
