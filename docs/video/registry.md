# Video Registry

`VideoRegistry` is the single catalog for registered videos.

Responsibilities:

- `register` / `register_path` / `get` / `locate` / `list_*`  
- Metadata + open reader  
- `discover(dataset_id)` via `VideoDiscovery`  
- `build_index()` + lookup helpers (`by_split`, `by_signer`, …)  
- Synthetic backend attachment for hermetic runs  

`VideoDiscovery` merges:

1. Filesystem scan of dataset raw roots  
2. Canonical annotation bundles  

`VideoLoader` opens readers through the registry without ad-hoc path handling in application code.
