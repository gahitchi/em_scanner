"""Deterministic synthetic replay, not measurement evidence."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from .pipeline import calibrate,gradient,spectrum,events
from .physics import electrode,helmholtz

def run(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    fs=1000; n=20000; t=np.arange(n)/fs; rng=np.random.default_rng(42)
    # Idealized sensor-domain noise, not a manufacturer's measured spectrum.
    common=np.column_stack([np.full(n,40e-6)+20e-9*np.sin(2*np.pi*50*t),np.full(n,10e-6),np.full(n,20e-6)])
    a=common+rng.normal(0,100e-12*np.sqrt(fs/2),(n,3))
    b=common+rng.normal(0,100e-12*np.sqrt(fs/2),(n,3))
    b[5000:5100,0]+=50e-9
    gain=1e5; v1=a*gain; v2=b*gain
    matrix=np.eye(3)/gain; a=calibrate(v1,[0]*3,matrix); b=calibrate(v2,[0]*3,matrix)
    avg,g=gradient(a,b,.8)
    f,asd=spectrum(g[:,0],fs,4096)
    induction=1e-9*np.sin(2*np.pi*73*t); electric=.01*np.sin(2*np.pi*10*t)
    ev=events(g[:,0],fs,20e-9,.02)
    file=out/'synthetic.npz'; np.savez_compressed(file,t_s=t,fluxgate1_V=v1,fluxgate2_V=v2,common_T=avg,gradient_T_per_m=g,induction_T=induction,electric_V_per_m=electric,frequency_Hz=f,gradient_asd_T_per_m_sqrtHz=asd)
    meta={'synthetic':True,'hardware_qualified':False,'sample_rate_Hz':fs,'sample_count':n,'baseline_m':.8,'seed':42,'injected_event_start_s':5.,'events':ev,'event_channel':'gradient_x_T_per_m','event_threshold':20e-9,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'ideal_electrode':electrode(10,.001),'ideal_coil_T_at_1uA':helmholtz(1e-6)}
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n'); return meta

def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',default='recordings/demo'); a=p.parse_args(); print(json.dumps(run(a.out),indent=2))
if __name__=='__main__': main()
