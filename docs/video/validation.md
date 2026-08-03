# Video Validation

`VideoValidator` checks:

| Check | Code examples |
|-------|----------------|
| Missing / unreadable | `file_missing`, `unreadable` |
| Zero-byte | `zero_byte` |
| Extension | `unknown_extension` |
| FPS / duration / frames / resolution | `invalid_*` |
| Codec / incomplete probe | `codec_unknown`, `incomplete_probe` |
| Checksum | `checksum_mismatch` |
| Duplicates | `duplicate_id`, `duplicate_path` |
| Annotation linkage | `missing_annotation` |

Returns `VideoValidationReport` with severity and status.
