# Dataset Manifests

Location: `data/manifests/<dataset_id>.json`

Produced by:

```bash
python -m signverse datasets manifest <id>
python -m signverse datasets validate --dataset <id> --write-manifest
```

## Fields

| Field | Description |
|-------|-------------|
| `dataset_name` | Human name |
| `dataset_id` | Stable id |
| `version` | Config version string |
| `source` | Homepage, download URL, citation |
| `license` | License object |
| `download_url` | Primary URL |
| `citation` | Bibliographic text |
| `number_of_videos` | Integer or **null** |
| `number_of_classes` | Integer or **null** |
| `languages` | List of codes |
| `checksum` | Optional registered digest |
| `last_update` | UTC timestamp |
| `expected_directory_layout` | LayoutSpec |
| `missing_files` | From last validation |
| `validation_status` | see validation.md |
| `raw_path` | Resolved raw root |
| `config_path` | YAML config path |

Model: `signverse.data.schemas.DatasetManifest`.
