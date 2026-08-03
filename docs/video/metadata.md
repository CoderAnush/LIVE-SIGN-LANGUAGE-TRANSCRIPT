# Video Metadata

`MetadataExtractor` probes:

- FPS, duration, frame count  
- Resolution, aspect ratio  
- Codec, container, bitrate  
- Color space (when backend provides it)  
- Size, checksum (optional), created/modified timestamps  

Models: `VideoMetadata`, `VideoStatistics`.

```python
from signverse.video import MetadataExtractor

meta = MetadataExtractor().extract("clip.mp4")
stats = MetadataExtractor().statistics(meta)
```
