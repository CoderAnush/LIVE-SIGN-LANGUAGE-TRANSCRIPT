# Canonical Landmark Models

| Model | Role |
|-------|------|
| `Landmark` | Single point (`x,y,z`, optional visibility/presence) |
| `LandmarkList` | Ordered points + optional expected count |
| `HandLandmarks` / `PoseLandmarks` / `FaceLandmarks` | Channel bundles |
| `HolisticLandmarks` | Multichannel frame payload |
| `FrameLandmarks` | Frame identity + holistic |
| `ExtractionResult` | Multi-frame job + statistics |
| `LandmarkMetadata` | Backend / schema / timing |

Counts (Holistic expectations): pose 33 · hands 21 · face 468.
