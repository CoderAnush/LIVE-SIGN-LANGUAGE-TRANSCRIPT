# Evaluation & Prediction

- `Evaluator` reports loss + classification metrics on labeled `TemporalSequence` sets  
- `Predictor` / `InferenceSession` map sequences → class ids and probabilities  
- Local torch path only — production ONNX/TRT runtime is a later phase  
