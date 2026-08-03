# VideoReader

Context-manager friendly reader:

```python
from signverse.video import VideoReader
from signverse.video.backends import SyntheticBackend

with VideoReader("clip.mp4", backend=SyntheticBackend(frame_count=30)) as reader:
    meta = reader.metadata()
    for frame in reader:
        ...
    reader.seek(10)
    frame = reader.read_at(10)
```

## Operations

| Method | Behavior |
|--------|----------|
| `open` / `close` / context manager | Resource lifecycle |
| `metadata` | Canonical `VideoMetadata` |
| `read` / `read_at` / `read_range` | Structural frames |
| `seek` | Cursor reposition |
| `__iter__` | Sequential traversal |

No resize, no color conversion, no augmentation.
