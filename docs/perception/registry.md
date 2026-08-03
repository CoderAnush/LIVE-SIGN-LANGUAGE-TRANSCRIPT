# Perception Registry

```python
from signverse.perception import PerceptionRegistry

registry = PerceptionRegistry()
extractor = registry.create_extractor("synthetic")
with extractor:
    ...
```

Provides:

- config load
- backend listing via discovery
- engine / extractor / batch extractor factories
