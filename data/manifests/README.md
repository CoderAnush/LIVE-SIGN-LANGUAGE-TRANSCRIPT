# data/manifests/

One `manifest.json` per registered dataset id (for example `wlasl.json`).

Manifests are created/updated by:

```bash
python -m signverse datasets manifest --dataset wlasl
```

They record identity, license, layout expectations, checksums, and validation status — not video bytes.
