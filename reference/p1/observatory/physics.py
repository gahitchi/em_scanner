"""Ideal SI-unit models, excluding environmental noise and geometry errors."""
import math
EPS0 = 8.8541878128e-12
KB = 1.380649e-23
MU0 = 4*math.pi*1e-7

def dipole_axial(moment, distance):
    if distance <= 0: raise ValueError('distance must be positive')
    return MU0*moment/(2*math.pi*distance**3)

def threshold(asd, bandwidth, snr=5):
    if min(asd, bandwidth, snr) < 0: raise ValueError('negative parameter')
    return asd*math.sqrt(bandwidth)*snr

def electrode(f, field, area=.01, resistance=1e10, capacitance=1e-11, temperature=298):
    if min(f, area, resistance, capacitance, temperature) <= 0: raise ValueError('positive parameters required')
    coupling=2*math.pi*f*EPS0*area
    z=resistance/math.sqrt(1+(2*math.pi*f*resistance*capacitance)**2)
    i_noise=math.sqrt(4*KB*temperature/resistance)
    return {'current_A':coupling*field, 'output_V_magnitude':abs(coupling*field*z), 'resistor_current_asd':i_noise, 'equivalent_E_asd':i_noise/coupling}

def helmholtz(current, radius=.25, turns=100):
    if radius <= 0 or turns <= 0: raise ValueError('invalid coil')
    return (4/5)**1.5*MU0*turns*current/radius
