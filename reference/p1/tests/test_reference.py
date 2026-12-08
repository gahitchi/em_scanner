import unittest,tempfile
import numpy as np
from observatory.physics import dipole_axial,threshold,electrode,helmholtz
from observatory.pipeline import calibrate,gradient,spectrum,events
from observatory.demo import run
class ReferenceTests(unittest.TestCase):
    def test_dipole(self): self.assertAlmostEqual(dipole_axial(1,10),2e-10,places=18)
    def test_threshold(self): self.assertAlmostEqual(threshold(1e-13,10),1.58113883e-12,places=20)
    def test_electrode(self):
        e=electrode(10,.001); self.assertAlmostEqual(e['current_A'],5.56325e-15,places=20); self.assertTrue(2e-4<e['equivalent_E_asd']<3e-4)
    def test_coil(self): self.assertAlmostEqual(helmholtz(1e-6),3.5967e-10,places=14)
    def test_calibration(self): np.testing.assert_allclose(calibrate([[2,3,4]],[1,1,1],np.eye(3)*2),[[2,4,6]])
    def test_gradient(self):
        a,g=gradient([[1,2,3]],[[3,4,5]],.5); np.testing.assert_allclose(a,[[2,3,4]]); np.testing.assert_allclose(g,[[4,4,4]])
    def test_common_mode(self): np.testing.assert_array_equal(gradient([[1,2,3]],[[1,2,3]],.8)[1],[[0,0,0]])
    def test_spectrum(self):
        fs=1000; x=np.sin(2*np.pi*50*np.arange(10000)/fs); f,a=spectrum(x,fs,1000); self.assertEqual(f[np.argmax(a)],50); self.assertAlmostEqual(np.sum(a*a)*(f[1]-f[0]),.5,places=4)
    def test_asd_white_noise(self):
        rng=np.random.default_rng(7); fs=1000; asd=1e-10; x=rng.normal(0,asd*np.sqrt(fs/2),200000); f,a=spectrum(x,fs,2048); self.assertTrue(.9<np.sqrt(np.mean(a[(f>20)&(f<400)]**2))/asd<1.1)
    def test_events(self):
        x=np.zeros(1000); x[205:255]=2; e=events(x,1000,1,.02); self.assertEqual(len(e),1); self.assertLessEqual(e[0]['alert_time_s']-.205,.02); self.assertEqual(e[0]['end_sample'],260)
    def test_invalid(self):
        for fn in [lambda:gradient([[1,2,3]],[[1,2,3]],0),lambda:calibrate([[float('nan'),2,3]],[0]*3,np.eye(3)),lambda:events([1],0,1),lambda:spectrum([1],1),lambda:electrode(0,1)]:
            with self.assertRaises(ValueError): fn()
    def test_demo(self):
        with tempfile.TemporaryDirectory() as d:
            m=run(d); self.assertTrue(m['synthetic']); self.assertFalse(m['hardware_qualified']); self.assertEqual(len(m['events']),1); self.assertLessEqual(m['events'][0]['alert_time_s']-5,.021)
if __name__=='__main__': unittest.main()
