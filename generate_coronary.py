"""
Coronary Artery Blood Flow Simulation
CFD analysis for stent placement optimization.
Author: Jesse Davidson, PhD
"""
import math

nx, ny, nz = 35, 35, 60
spacing = 0.3  # High resolution for small vessels
origin = (-5, -5, 0)

# Coronary artery with stenosis
artery_radius = 2.0  # mm (typical coronary)
stenosis_location = 10.0  # mm along z
stenosis_severity = 0.6  # 60% blockage

def get_artery_radius(z):
    """Artery radius varying with stenosis."""
    # Stenosis region
    if 8 < z < 12:
        stenosis_profile = math.exp(-((z - stenosis_location)**2) / 2)
        return artery_radius * (1 - stenosis_severity * stenosis_profile)
    return artery_radius

def is_in_artery(x, y, z):
    r = math.sqrt(x**2 + y**2)
    return r < get_artery_radius(z)

def get_velocity(x, y, z):
    r = math.sqrt(x**2 + y**2)
    local_radius = get_artery_radius(z)
    
    if r >= local_radius:
        return (0, 0, 0)
    
    # Poiseuille flow with stenosis acceleration
    v_base = 400  # mm/s average coronary flow
    
    # Parabolic profile
    profile = 1 - (r / local_radius)**2
    
    # Stenosis acceleration (continuity)
    area_ratio = (artery_radius / local_radius)**2
    
    vz = v_base * profile * area_ratio * 2  # Factor 2 for peak velocity
    
    # Post-stenotic turbulence
    if 12 < z < 16:
        turbulence = 0.1 * vz * math.sin(z * 10) * math.cos(r * 5)
        vx = turbulence * math.cos(math.atan2(y, x))
        vy = turbulence * math.sin(math.atan2(y, x))
    else:
        vx, vy = 0, 0
    
    return (vx, vy, vz)

velocity = []
speed = []
wss = []
stenosis_mask = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            vx, vy, vz = get_velocity(x, y, z)
            spd = math.sqrt(vx**2 + vy**2 + vz**2)
            
            velocity.append((vx, vy, vz))
            speed.append(spd)
            
            # Wall shear stress
            r = math.sqrt(x**2 + y**2)
            local_r = get_artery_radius(z)
            if local_r - 0.5 < r < local_r:
                wss.append(spd * 0.05)
            else:
                wss.append(0)
            
            # Stenosis region marker
            if 8 < z < 12 and r < local_r:
                stenosis_mask.append(1.0)
            elif r < local_r:
                stenosis_mask.append(0.5)
            else:
                stenosis_mask.append(0.0)

with open("coronary_stenosis_flow.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nCoronary Artery Stenosis Flow\nASCII\n")
    f.write(f"DATASET STRUCTURED_POINTS\nDIMENSIONS {nx} {ny} {nz}\n")
    f.write(f"ORIGIN {origin[0]} {origin[1]} {origin[2]}\n")
    f.write(f"SPACING {spacing} {spacing} {spacing}\n")
    f.write(f"POINT_DATA {nx*ny*nz}\n")
    
    f.write("VECTORS velocity float\n")
    for vx, vy, vz in velocity:
        f.write(f"{vx:.2f} {vy:.2f} {vz:.2f}\n")
    
    f.write("SCALARS speed float\nLOOKUP_TABLE default\n")
    for v in speed:
        f.write(f"{v:.2f}\n")
    
    f.write("SCALARS wall_shear_stress float\nLOOKUP_TABLE default\n")
    for v in wss:
        f.write(f"{v:.4f}\n")
    
    f.write("SCALARS stenosis_region float\nLOOKUP_TABLE default\n")
    for v in stenosis_mask:
        f.write(f"{v:.1f}\n")

print("Generated: coronary_stenosis_flow.vtk")
print("Shows 60% stenosis with flow acceleration and post-stenotic turbulence")
