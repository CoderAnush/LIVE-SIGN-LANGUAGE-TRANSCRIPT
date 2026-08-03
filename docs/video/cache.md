# Video Cache

`VideoCache` provides:

- LRU metadata cache  
- Path cache  
- Reader slot cache  
- `FrameCacheInterface` stub (image cache not implemented in Phase 3)  
- `DiskCacheHooks` for metadata JSON paths  

```python
from signverse.video import VideoCache

cache = VideoCache(metadata_capacity=128)
```
