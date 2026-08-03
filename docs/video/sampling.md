# Frame Sampling

`FrameSampler` modes (indices only):

| Mode | Behavior |
|------|----------|
| `original` | All frames |
| `every_n` | Every N frames |
| `target_fps` | Downsample to target FPS |
| `fixed_interval` | Fixed index interval |
| `time_interval` | Time-based step |
| `random` | Random subset |
| `deterministic` | Seeded random subset |

No resizing. No color conversion. Emits `FrameReference` or structural `FrameInfo`.
