"""Approximate full severity matrices after Machado et al. (2009), DOI 10.1109/TVCG.2009.113."""
import numpy as np
from matplotlib.colors import to_rgb,to_hex
rgb=np.array([to_rgb(h) for h in ['#225D91','#B54716','#007D70','#CCD1D6','#B6DEDA','#FAD8BA','#C5D9F0']])
x=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
for name,M in [
 ('protan',[[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]]),
 ('deutan',[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]]),
 ('tritan',[[1.255528,-.076749,-.178779],[-.078411,.930809,.147602],[.004733,.691367,.303900]])]:
    y=np.clip(x@np.array(M).T,0,1)
    print(name,*map(to_hex,np.where(y<=.0031308,12.92*y,1.055*y**(1/2.4)-.055)))
