# Perception Configuration

File: `configs/perception/default.yaml`

| Key | Meaning |
|-----|---------|
| `backend` | `synthetic` / `mediapipe_holistic` / hands / pose / face |
| `min_detection_confidence` | MediaPipe detect threshold |
| `min_tracking_confidence` | MediaPipe track threshold |
| `model_complexity` | 0–2 |
| `max_num_hands` | Hands solution |
| `static_image_mode` | Per-frame detect mode |
| `device` | `cpu` / `gpu` / `auto` (recorded for ops) |
| `num_threads` | Threading hint |
| `cache_enabled` / `cache_capacity` | Result cache |

Load:

```python
from signverse.perception import PerceptionConfig
cfg = PerceptionConfig.load_default()
```
