"""Offline calibrated signal reference; arrays must be contiguous and valid."""
import numpy as np
from scipy.signal import welch

def validate(data, columns):
    a=np.asarray(data,dtype=float)
    if a.ndim!=2 or a.shape[1]!=columns or len(a)==0 or not np.isfinite(a).all():
        raise ValueError('invalid samples')
    return a

def calibrate(volts, offset, matrix):
    a=validate(volts,3); o=np.asarray(offset,float); m=np.asarray(matrix,float)
    if o.shape!=(3,) or m.shape!=(3,3) or not np.isfinite(o).all() or not np.isfinite(m).all() or np.linalg.matrix_rank(m)!=3:
        raise ValueError('invalid calibration')
    return (a-o)@m.T

def gradient(a,b,baseline):
    a=validate(a,3); b=validate(b,3)
    if a.shape!=b.shape or not np.isfinite(baseline) or baseline<=0: raise ValueError('invalid geometry or samples')
    return (a+b)/2,(b-a)/baseline

def spectrum(data,fs,nperseg=1024):
    x=np.asarray(data,float)
    if x.ndim!=1 or len(x)<2 or not np.isfinite(x).all() or not np.isfinite(fs) or fs<=0 or nperseg<2: raise ValueError('invalid spectrum input')
    f,p=welch(x,fs=fs,nperseg=min(nperseg,len(x)),window='hann',detrend='constant',scaling='density')
    return f,np.sqrt(np.maximum(p,0))

def events(data,fs,threshold,window_s=.02,baseline=0.):
    """Block peak detector; threshold in physical units; known baseline independently calibrated.
    Adjacent flagged blocks merge. Report detection time at end of first complete block.
    Last partial block excluded; no claim of real-time execution or false alarm control.
    """
    x=np.asarray(data,float)
    if x.ndim!=1 or not np.isfinite(x).all() or not np.isfinite([fs,threshold,window_s,baseline]).all() or min(fs,threshold,window_s)<=0: raise ValueError('invalid detector input')
    n=max(1,int(round(fs*window_s))); results=[]
    for i in range(0,len(x)-n+1,n):
        peak=float(np.max(np.abs(x[i:i+n]-baseline)))
        if peak>=threshold:
            if results and results[-1]['end_sample']==i:
                results[-1]['end_sample']=i+n; results[-1]['peak']=max(peak,results[-1]['peak'])
            else: results.append({'start_sample':i,'end_sample':i+n,'alert_time_s':(i+n)/fs,'peak':peak})
    return results
