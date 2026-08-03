# Dataset Validation

`DatasetValidator` checks structure only (no MediaPipe, no decoding of video content).

## Checks

- Raw root exists  
- Required directories  
- Expected files  
- Annotation files  
- Optional SHA-256 of annotations when configured  
- Duplicate basenames under the raw tree (warnings)  
- Placeholder-only trees (README scaffolding) → `not_present`  

## Status values

| Status | Meaning |
|--------|---------|
| `unknown` | Not yet assessed |
| `not_present` | Missing or scaffold-only |
| `present_unvalidated` | Content inferred, no report |
| `valid` | Structure requirements met |
| `invalid` | Structural / checksum errors |
| `partial` | Reserved for incomplete installs |

Report model: `ValidationReport`.
