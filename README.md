# NutriConnect: Intelligent Food Analysis for Safer and Healthier Living


## Project Overview
A personalized nutrition and wellness assistant that analyzes fruit and vegetable intake based on user profile, medical conditions, and detected food freshness. It provides smart recommendations, calorie insights, and lifestyle-based guidance using Fitbit data and custom rules.

## Features
- Real-time food detection using YOLOv8
- Support for 55 different food classes
- Calorie estimation per 100g of detected food items
- Web interface using Streamlit
- Support for both image upload and camera capture
- Bounding box visualization with confidence scores

## Model Architecture
- Base model: YOLOv8n (nano version)
- Input size: 640x640 pixels
- Batch size: 32
- Learning rate: 3e-4
- Training epochs: 45

## Performance Metrics
- mAP50: ~0.8 (80% accuracy at 50% IoU)
- Precision: ~0.8
- Recall: ~0.75
  
## Usage

1. Run the Streamlit application:
```bash
streamlit run Sapp.py
```


## Supported Food Classes
The model can detect 55 different food items including:
- Green foods: asparagus, avocados, broccoli, cabbage, etc.
- White/Beige foods: banana, cauliflower, garlic, mushroom, etc.
- Purple/Red foods: beetroot, blackberry, cherry, eggplant, etc.
- Orange/Yellow foods: apricot, carrot, corn, mango, etc.

## Team Members
- Lavanya Bhati
- Navya Thakur


## Course Information
Major Project-1
Jaypee Institute of Information Technology Sec-62


