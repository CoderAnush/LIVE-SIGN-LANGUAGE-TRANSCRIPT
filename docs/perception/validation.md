# Perception Validation

`LandmarkValidator` checks:

- missing hands (warning)
- invalid coordinates (soft range)
- visibility / presence / confidence ranges
- malformed counts (hands require full 21 when detected)
- duplicate landmark indices
- frame geometry consistency

Reports: `PerceptionValidationReport`.
