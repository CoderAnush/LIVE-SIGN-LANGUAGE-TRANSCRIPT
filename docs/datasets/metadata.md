# Video Metadata Schema

Implemented as Pydantic model `signverse.data.schemas.VideoMetadata`.

| Field | Type | Notes |
|-------|------|-------|
| `video_id` | string | Required |
| `dataset` | string | Dataset id |
| `split` | string? | train/val/test |
| `language` | string? | Language pack / SL code |
| `signer_id` | string? | Anonymized signer key |
| `duration` | float? | Seconds, ≥ 0 |
| `fps` | float? | > 0 |
| `resolution` | string? | e.g. `1920x1080` |
| `frame_count` | int? | ≥ 0 |
| `license` | string? | SPDX or short name |
| `checksum` | string? | Content hash |
| `created_at` | datetime? | UTC |
| `updated_at` | datetime? | UTC |

Phase 1 ships **schema only**. No fabricated sample rows are generated.
