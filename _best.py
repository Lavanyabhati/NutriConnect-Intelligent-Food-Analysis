import torch
from ultralytics.nn.tasks import DetectionModel
from ultralytics.cfg import get_cfg
from datetime import datetime

cfg = get_cfg(model='yolov8n.yaml')
model = DetectionModel(cfg)
model.eval()

dummy_data = {
    'date': datetime.now().isoformat(),
    'version': '8.3.38',
    'license': 'AGPL-3.0 (https://ultralytics.com/license)',
    'docs': 'https://docs.ultralytics.com',
    'epoch': -1,
    'best_fitness': None,
    'model': model,
    'ema': None,
    'updates': None,
    'optimizer': None,
    'train_args': {
        'task': 'detect',
        'mode': 'train',
        'model': 'yolov8n.yaml',
        'data': 'coco128.yaml',
        'epochs': 100
    },
    'train_metrics': {
        'metrics/precision(B)': 0.0,
        'metrics/recall(B)': 0.0,
        'metrics/mAP50(B)': 0.0,
        'metrics/mAP50-95(B)': 0.0,
        'val/box_loss': 0.0
    },
    'train_results': {
        'epoch': [],
        'time': [],
        'train/box_loss': [],
        'train/cls_loss': [],
        'train/dfl_loss': []
    }
}

torch.save(dummy_data, 'dummy_best.pt')
print("Dummy best.pt file created successfully!")
