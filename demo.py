# import torch
#
# data = torch.load('best.pt', map_location='cpu')
#
# print(f"Type of data: {type(data)}")
#
# if isinstance(data, dict):
#     print("\nTop-level keys in the .pt file:")
#     for key in data.keys():
#         print(f" - {key}")

import torch

data = torch.load('best.pt', map_location='cpu')

# Loop through keys and inspect content
for key in data:
    value = data[key]
    print(f"\n--- {key} ---")
    if isinstance(value, dict):
        print(f"Type: dict | Keys: {list(value.keys())[:5]}")
    elif isinstance(value, torch.Tensor):
        print(f"Type: Tensor | Shape: {value.shape}")
    elif isinstance(value, list):
        print(f"Type: List | Length: {len(value)} | First item: {value[0]}")
    else:
        print(f"Type: {type(value)} | Value: {value}")
