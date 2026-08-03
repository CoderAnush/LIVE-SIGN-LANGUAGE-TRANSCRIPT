# Feature Schemas

Each `FeatureSpec` records:

- name, description, units  
- range_min / range_max  
- dtype (float/int/bool/categorical)  
- group  
- source_geometry path  

`FrameFeatures` carries the aligned `FeatureSchema` with the `FeatureVector`.
