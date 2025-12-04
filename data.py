import numpy as np
from PIL import Image
import os

# Folder paths
folders = [
    "dataset/train/fresh",
    "dataset/train/stale",
    "dataset/val/fresh",
    "dataset/val/stale"
]

# Create folders if missing
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# Function to create dummy images
def create_dummy_images(folder, num_images=10):
    for i in range(num_images):
        # Random color bias for "fresh" (greenish) and "stale" (brownish)
        if "fresh" in folder:
            color = np.random.randint(0, 100, (128, 128, 3))
            color[..., 1] += 100  # boost green channel
        else:
            color = np.random.randint(50, 150, (128, 128, 3))
            color[..., 0] += 50   # boost red channel

        img = Image.fromarray(np.uint8(color))
        img.save(os.path.join(folder, f"dummy_{i}.jpg"))

# Generate images
for folder in folders:
    create_dummy_images(folder, num_images=15)

print("✅ Dummy dataset generated successfully.")

