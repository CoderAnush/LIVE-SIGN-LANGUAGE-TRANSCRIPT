# MediaPipe Isolation

Adapters:

| Engine | Solution |
|--------|----------|
| `MediaPipeHolisticEngine` | `mp.solutions.holistic` |
| `MediaPipeHandsEngine` | `mp.solutions.hands` |
| `MediaPipePoseEngine` | `mp.solutions.pose` |
| `MediaPipeFaceEngine` | `mp.solutions.face_mesh` |
| `SyntheticHolisticEngine` | hermetic tests (no dependency) |

Install:

```bash
pip install 'signverse[perception]'
```

Converters map landmarks → `Landmark` / `HolisticLandmarks` immediately and discard raw MP objects.
