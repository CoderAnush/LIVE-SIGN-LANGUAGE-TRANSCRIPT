# License Management

`LicenseManager` exposes license metadata from dataset configs:

- License name / SPDX (if known)  
- Citation  
- Notes / restrictions  
- Commercial usage classification  
- Attribution requirement  
- Redistribution policy  

```bash
python -m signverse datasets info wlasl
```

Operators must still **read official licenses** before training or redistribution. Config notes are not legal advice.
