# Geometry Registry

```python
from signverse.geometry import GeometryRegistry
from signverse.perception import PerceptionRegistry

geom = GeometryRegistry()
perc = PerceptionRegistry()
# extract HolisticLandmarks via perception…
skeleton = geom.compute(holistic_landmarks)
```
