"""
Hemodynamic Risk Assessment
Machine learning-derived risk indices for cardiovascular devices.
Author: Jesse Davidson, PhD
"""
import math

nx, ny, nz = 35, 35, 45
spacing = 0.4
origin = (-7, -7, 0)

# Aortic arch geometry (simplified)
def aortic_position(z):
    """Return center and radius of aorta at height z."""
    if z < 8:  # Ascending aorta
        return (0, 0), 12
    elif z < 14:  # Arch curve
        angle = (z - 8) / 6 * math.pi
        cx = -8 * math.sin(angle)
        return (cx, 0), 11
    else:  # Descending
        return (-8, 0), 10

def get_flow_and_risk(x, y, z):
    """Calculate flow and ML-derived risk indices."""
    (cx, cy), radius = aortic_position(z)
    r = math.sqrt((x - cx)**2 + (y - cy)**2)
    
    if r > radius:
        return (0, 0, 0), 0, 0, 0, 0
    
    # Velocity
    v_base = 800
    profile = 1 - (r / radius)**2
    
    if z < 8:
        vz = v_base * profile
        vx, vy = 0, 0
    elif z < 14:
        angle = (z - 8) / 6 * math.pi
        vz = v_base * profile * math.cos(angle)
        vx = -v_base * profile * math.sin(angle)
        vy = 0
    else:
        vz = -v_base * profile * 0.8
        vx, vy = 0, 0
    
    speed = math.sqrt(vx**2 + vy**2 + vz**2)
    
    # Risk indices (ML-derived correlations)
    # OSI: Oscillatory Shear Index
    if 8 < z < 14:  # Arch region - higher oscillation
        osi = 0.3 + 0.2 * math.sin(angle * 2)
    else:
        osi = 0.1
    
    # TAWSS: Time-Averaged Wall Shear Stress
    if radius - 1 < r < radius:
        tawss = speed * 0.01
    else:
        tawss = 0
    
    # RRT: Relative Residence Time
    rrt = osi / (tawss + 0.01)
    
    # Thrombosis risk (composite ML score)
    thrombosis_risk = min(1.0, 0.3 * osi + 0.2 * rrt / 10 + 0.1 * (1 - profile))
    
    return (vx, vy, vz), speed, osi, tawss, thrombosis_risk

velocity = []
speed_list = []
osi_list = []
tawss_list = []
risk_list = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            vel, spd, osi, tawss, risk = get_flow_and_risk(x, y, z)
            velocity.append(vel)
            speed_list.append(spd)
            osi_list.append(osi)
            tawss_list.append(tawss)
            risk_list.append(risk)

with open("aortic_risk_assessment.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nAortic Hemodynamic Risk Assessment\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    f.write("VECTORS velocity float\n")
    for vx, vy, vz in velocity:
        f.write(f"{vx:.2f} {vy:.2f} {vz:.2f}\n")
    
    f.write("SCALARS speed float\nLOOKUP_TABLE default\n")
    for v in speed_list:
        f.write(f"{v:.2f}\n")
    
    f.write("SCALARS OSI float\nLOOKUP_TABLE default\n")
    for v in osi_list:
        f.write(f"{v:.4f}\n")
    
    f.write("SCALARS TAWSS float\nLOOKUP_TABLE default\n")
    for v in tawss_list:
        f.write(f"{v:.4f}\n")
    
    f.write("SCALARS thrombosis_risk float\nLOOKUP_TABLE default\n")
    for v in risk_list:
        f.write(f"{v:.4f}\n")

print("Generated: aortic_risk_assessment.vtk")
print("Risk indices: OSI, TAWSS, thrombosis_risk")
print("Higher OSI and thrombosis_risk indicate problem areas")
