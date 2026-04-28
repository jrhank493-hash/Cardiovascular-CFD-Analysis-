"""
Stent Design Optimization Analysis
Comparing different stent geometries for optimal hemodynamics.
Author: Jesse Davidson, PhD
"""
import math

nx, ny, nz = 30, 30, 50
spacing = 0.25
origin = (-3.75, -3.75, 0)

vessel_radius = 1.5  # mm (post-stent)

def generate_stent_flow(stent_type, filename):
    """Generate flow field for different stent designs."""
    
    velocity = []
    speed = []
    recirculation = []
    drug_concentration = []
    
    for k in range(nz):
        z = origin[2] + k * spacing
        for j in range(ny):
            y = origin[1] + j * spacing
            for i in range(nx):
                x = origin[0] + i * spacing
                
                r = math.sqrt(x**2 + y**2)
                
                if r > vessel_radius:
                    velocity.append((0, 0, 0))
                    speed.append(0)
                    recirculation.append(0)
                    drug_concentration.append(0)
                    continue
                
                # Base flow
                v_base = 500
                profile = 1 - (r / vessel_radius)**2
                vz = v_base * profile
                
                # Stent strut effects (every 2mm)
                strut_spacing = 2.0
                near_strut = (z % strut_spacing) < 0.5
                
                if stent_type == "thick_strut":
                    # Thick struts cause more flow disturbance
                    if near_strut and r > vessel_radius - 0.3:
                        vz *= 0.3
                        recirculation_val = 0.8
                    else:
                        recirculation_val = 0.1
                        
                elif stent_type == "thin_strut":
                    # Thin struts - less disturbance
                    if near_strut and r > vessel_radius - 0.15:
                        vz *= 0.6
                        recirculation_val = 0.3
                    else:
                        recirculation_val = 0.05
                        
                else:  # drug_eluting
                    # Drug-eluting with optimized geometry
                    if near_strut and r > vessel_radius - 0.2:
                        vz *= 0.5
                        recirculation_val = 0.4
                    else:
                        recirculation_val = 0.08
                
                # Drug concentration (for drug-eluting stent)
                if stent_type == "drug_eluting":
                    if near_strut:
                        drug = math.exp(-(vessel_radius - r) / 0.3)
                    else:
                        drug = math.exp(-(vessel_radius - r) / 0.5) * 0.3
                else:
                    drug = 0
                
                velocity.append((0, 0, vz))
                speed.append(vz)
                recirculation.append(recirculation_val)
                drug_concentration.append(drug)
    
    with open(filename, "w") as f:
        f.write(f"# vtk DataFile Version 2.0\nStent Flow - {stent_type}\nASCII\n")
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
        
        f.write("SCALARS recirculation_risk float\nLOOKUP_TABLE default\n")
        for v in recirculation:
            f.write(f"{v:.3f}\n")
        
        f.write("SCALARS drug_concentration float\nLOOKUP_TABLE default\n")
        for v in drug_concentration:
            f.write(f"{v:.4f}\n")
    
    print(f"Generated: {filename}")

# Generate three stent designs
generate_stent_flow("thick_strut", "stent_thick_strut.vtk")
generate_stent_flow("thin_strut", "stent_thin_strut.vtk")
generate_stent_flow("drug_eluting", "stent_drug_eluting.vtk")

print("\nCompare recirculation_risk between designs")
print("Lower recirculation = better healing, less restenosis")
