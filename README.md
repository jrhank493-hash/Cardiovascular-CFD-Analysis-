# Cardiovascular Device CFD Analysis Portfolio
**Author: Jesse Davidson, PhD**  
**Biomedical Engineer | Machine Learning Engineer**  
**IBM Watson Health | Former Medtronic**

---

## Overview

Computational Fluid Dynamics (CFD) analysis of cardiovascular devices and hemodynamics, combining medical device engineering expertise with machine learning-derived risk indices. This portfolio demonstrates proficiency in ParaView visualization workflows for FDA regulatory submissions.

---

## Contents (6 VTK files)

### heart-valve-flow/
**Prosthetic Heart Valve Hemodynamics**
- `valve_flow_systole.vtk` - Systolic flow through mechanical valve

| Scalar | Description |
|--------|-------------|
| velocity | 3D flow vectors (mm/s) |
| speed | Flow magnitude |
| wall_shear_stress | WSS for wear prediction |
| pressure_mmHg | Pressure distribution |

### blood-vessel-cfd/
**Coronary Artery Stenosis Analysis**
- `coronary_stenosis_flow.vtk` - 60% stenosis with post-stenotic turbulence

| Feature | Clinical Relevance |
|---------|-------------------|
| Flow acceleration | Jet velocity through stenosis |
| Turbulence | Platelet activation risk |
| WSS | Plaque vulnerability |

### device-optimization/
**Stent Design Comparison**
- `stent_thick_strut.vtk` - Traditional design
- `stent_thin_strut.vtk` - Modern thin-strut
- `stent_drug_eluting.vtk` - DES with drug diffusion

### hemodynamics/
**ML-Derived Risk Assessment**
- `aortic_risk_assessment.vtk` - Aortic arch with risk indices

| Index | Meaning |
|-------|---------|
| OSI | Oscillatory Shear Index (disturbed flow) |
| TAWSS | Time-Averaged Wall Shear Stress |
| thrombosis_risk | ML-predicted clot risk |

---

## ParaView Workflows

### StreamTracer for Flow Visualization
```
1. Open valve_flow_systole.vtk → Apply
2. Filters → Stream Tracer
3. Seed Type: Point Cloud (place at inlet)
4. Vectors: velocity
5. Color by: speed
```

### Wall Shear Stress Analysis
```
1. Threshold filter → wall_shear_stress > 0
2. Shows only wall regions
3. Color by WSS magnitude
4. Blue=low (thrombosis), Red=high (wear)
```

### Risk Index Visualization
```
1. Open aortic_risk_assessment.vtk
2. Contour at speed=100 (vessel surface)
3. Color by thrombosis_risk
4. Red regions = high risk
```

### Stent Comparison
```
1. Open all three stent files
2. Apply same coloring (recirculation_risk)
3. Compare: thin_strut has lowest risk
```

---

## Clinical Applications

| Application | Files Used |
|-------------|-----------|
| Valve design validation | valve_flow_systole.vtk |
| Stent selection | stent_*.vtk comparison |
| Surgical planning | coronary_stenosis_flow.vtk |
| Risk stratification | aortic_risk_assessment.vtk |

---

## Technical Skills Demonstrated

- CFD simulation and visualization
- Medical device design (FDA/ISO compliance)
- Machine learning risk prediction
- ParaView workflow automation
- Cardiovascular biomechanics

---

## Requirements
- ParaView 5.x (paraview.org)
- Python 3.x (to regenerate data)

---

## Contact
**Jesse Davidson, PhD**  
freelanceai29@gmail.com

## License
MIT License - See LICENSE file
