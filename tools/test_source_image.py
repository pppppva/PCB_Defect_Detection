# 本文件用于测试单张图片，用于检测模型最简效果，后续可以在Gui界面调节其他参数

import os
from ultralytics import YOLO

# 获取当前脚本所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 拼接模型路径
model_path = os.path.join(current_dir, 'runs', 'detect', 'train', 'weights', 'best.pt')

model = YOLO(model_path)

results = model('test_image/01test.jpg', save=True, conf=0.5)
print("测试完成，结果保存在 runs/detect/predict/")