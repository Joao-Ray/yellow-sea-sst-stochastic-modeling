import numpy as np
def xyz(x,y):
 x,y=np.deg2rad(x),np.deg2rad(y);return np.c_[np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]
