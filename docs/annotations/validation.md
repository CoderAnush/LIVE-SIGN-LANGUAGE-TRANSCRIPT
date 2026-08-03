# Annotation Validation

`AnnotationValidator.validate(bundle) → AnnotationValidationReport`

Operates on **canonical** bundles only.

## Checks

| Code | Severity | Description |
|------|----------|-------------|
| `empty_bundle` | error | No videos |
| `missing_label` | error | No gloss / sentence / frame label |
| `duplicate_id` | error | Duplicate video / gloss / signer ids |
| `invalid_timestamp` | error | Negative or inverted times |
| `broken_reference` | error | Split or nested id mismatches |
| `split_inconsistency` | error | Conflicting split assignment |
| `signer_inconsistency` | warning | Signer not listed on bundle |
| `video_count_mismatch` | warning | Metadata count ≠ len(videos) |
| `malformed_metadata` | error | Empty ids / missing provenance |

## Status

- `valid` — no issues or only info  
- `warnings` — warnings only  
- `invalid` — any error  

Reports expose `to_dict()` for CLI / JSON tooling.
