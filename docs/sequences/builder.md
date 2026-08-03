# Sequence Builder

| Mode | Behavior |
|------|----------|
| `fixed` | Chunks of `window_size` (non-overlapping stride = window) |
| `sliding` | Windows of `window_size` advanced by `stride` (overlap when stride < window) |
| `variable` | Single sequence spanning the full frame stream |

Config: `configs/sequences/default.yaml`.
