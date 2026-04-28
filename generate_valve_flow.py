"""
Heart Valve Flow Simulation
CFD analysis of prosthetic heart valve hemodynamics.
Author: Jesse Davidson, PhD
Biomedical Engineer | IBM Watson Health
"""
import math

# Grid parameters (mm scale, cardiac anatomy)
nx, ny, nz = 40, 40, 50
spacing = 0.5  # 0.5mm resolution
origin = (-10, -10, 0)

# Valve geometry parameters
valve_radius = 12.0  # mm (typical aortic valve)
leaflet_angle = 30  # degrees (open position)

def is_in_valve_region(x, y, z):
    """Define prosthetic valve geometry."""
    r = math.sqrt(x**2 + y**2)
    
    # Valve annulus (ring)
    in_annulus = (10 < z < 15 and valve_radius - 2 < r < valve_radius + 2)
    
    # Leaflets (3 leaflets, partially open)
    in_leaflet = False
    if 10 < z < 18:
        for i in range(3):
            angle = i * 2 * math.pi / 3
            leaflet_x = valve_radius * 0.7 * math.cos(angle)
            leaflet_y = valve_radius * 0.7 * math.sin(angle)
            dist_to_leaflet = math.sqrt((x - leaflet_x)**2 + (y - leaflet_y)**2)
            if dist_to_leaflet < 3 and r > 5:
                in_leaflet = True
    
    # Flow channel (aorta above, ventricle below)
    in_aorta = (z > 15 and r < valve_radius - 1)
    in_ventricle = (z < 10 and r < valve_radius + 3)
    
    return in_annulus or in_leaflet or in_aorta or in_ventricle

def get_blood_velocity(x, y, z, phase='systole'):
    """Calculate blood flow velocity during cardiac cycle."""
    r = math.sqrt(x**2 + y**2)
    
    if r > valve_radius + 2:
        return (0, 0, 0)
    
    # Peak velocity (m/s converted to mm/s for scale)
    v_peak = 1200 if phase == 'systole' else 200  # mm/s
    
    # Parabolic profile
    if r < valve_radius:
        profile = (1 - (r / valve_radius)**2)
    else:
        profile = 0
    
    # Jet acceleration through valve
    if 10 < z < 18:
        jet_factor = 1.5  # Acceleration through orifice
    else:
        jet_factor = 1.0
    
    # Swirl component (helical flow in aorta)
    if z > 15:
        theta = math.atan2(y, x)
        swirl = 0.1 * v_peak * profile
        vx = -swirl * math.sin(theta)
        vy = swirl * math.cos(theta)
    else:
        vx, vy = 0, 0
    
    vz = v_peak * profile * jet_factor
    
    return (vx, vy, vz)

# Generate flow field
velocity = []
speed = []
wall_shear = []
pressure = []

for k in range(nz):
    z = origin[2] + k * spacing
    for j in range(ny):
        y = origin[1] + j * spacing
        for i in range(nx):
            x = origin[0] + i * spacing
            
            vx, vy, vz = get_blood_velocity(x, y, z)
            spd = math.sqrt(vx**2 + vy**2 + vz**2)
            
            velocity.append((vx, vy, vz))
            speed.append(spd)
            
            # Wall shear stress (simplified)
            r = math.sqrt(x**2 + y**2)
            if valve_radius - 2 < r < valve_radius:
                wss = spd * 0.1  # Proportional to velocity gradient
            else:
                wss = 0
            wall_shear.append(wss)
            
            # Pressure (Bernoulli approximation)
            p_base = 120  # mmHg systolic
            p = p_base - 0.5 * 0.001 * spd**2 / 133.3  # Dynamic pressure
            pressure.append(max(0, p))

# Write flow field
with open("valve_flow_systole.vtk", "w") as f:
    f.write("# vtk DataFile Version 2.0\nHeart Valve Flow - Systole\nASCII\n")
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
    for v in wall_shear:
        f.write(f"{v:.4f}\n")
    
    f.write("SCALARS pressure_mmHg float\nLOOKUP_TABLE default\n")
    for v in pressure:
        f.write(f"{v:.2f}\n")

print("Generated: valve_flow_systole.vtk")
print("Use StreamTracer for flow visualization")
print("Color by speed, wall_shear_stress, or pressure")
