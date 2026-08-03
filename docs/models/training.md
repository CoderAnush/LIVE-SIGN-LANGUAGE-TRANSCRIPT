# Training

`Trainer` owns the loop:

- Mini-batch SGD with Adam / AdamW / SGD / RMSProp  
- StepLR / Cosine / ReduceLROnPlateau  
- Grad clipping, optional CUDA AMP hooks  
- Best + latest checkpoints (model, optimizer, scheduler, metrics, config)  
- Resume from checkpoint  
- Early stopping on validation accuracy  

Config: `configs/models/baseline_rnn.yaml`
