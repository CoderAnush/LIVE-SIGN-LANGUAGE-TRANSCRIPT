# Padding & Masking

- Modes: `zero` / `constant` pad values  
- Side: `right` or `left`  
- Masks: `padding_mask` (bool), `attention_mask` (0/1 float), `sequence_mask`  

Padded timesteps are never treated as real frames by validators counting `true_length`.
