于3.26编写

runs文件需要删除重新训练模型，之前的模型训练次数在81次，效果理想，可以再试一次

在该主目录下执行`yolo detect train model=yolov8s.pt data=./pcb_dataset/pcb.yaml epochs=100 imgsz=640 device=0`训练100次试试

Gui界面及其功能目前完善，没有默认模型，使用Gui目录下的为3.23号训练的模型

tools文件下的test_source_image.py会调用runs文件夹，关于图像处理即picture_processing.py文件需要第二次改，还未完善功能，完善后重新使用DEEPPcb自带的数据标签功能重新训练新的数据集