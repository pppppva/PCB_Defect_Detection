import sys
import os
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QFileDialog,
                             QTextEdit, QGroupBox, QGridLayout,
                             QDoubleSpinBox, QCheckBox, QProgressBar,
                             QMessageBox, QFrame, QSpinBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap, QImage, QFont, QTextOption
from ultralytics import YOLO


class DetectThread(QThread):
    """检测线程，避免界面卡顿"""
    finished = pyqtSignal(object, str)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, model, image, conf, iou, imgsz, show_labels, show_conf):
        super().__init__()
        self.model = model
        self.image = image
        self.conf = conf
        self.iou = iou
        self.imgsz = imgsz
        self.show_labels = show_labels
        self.show_conf = show_conf

    def run(self):
        try:
            self.progress.emit("正在推理...")
            results = self.model(
                self.image,
                conf=self.conf,
                iou=self.iou,
                imgsz=self.imgsz
            )
            result = results[0]

            annotated = result.plot(
                labels=self.show_labels,
                conf=self.show_conf
            )

            boxes = result.boxes
            stats = ""
            if boxes is not None and len(boxes) > 0:
                num = len(boxes)
                stats = f"检测到 {num} 个缺陷\n"

                class_counts = {}
                for box in boxes:
                    cls = int(box.cls)
                    class_name = self.model.names[cls]
                    class_counts[class_name] = class_counts.get(class_name, 0) + 1

                stats += "\n类别统计:\n"
                for name, count in class_counts.items():
                    stats += f"  • {name}: {count} 个\n"

                stats += "\n详细结果:\n"
                for i, box in enumerate(boxes):
                    cls = int(box.cls)
                    conf_val = float(box.conf)
                    class_name = self.model.names[cls]
                    stats += f"  {i + 1}. {class_name} - 置信度: {conf_val:.2f}\n"
            else:
                stats = "未检测到缺陷"

            self.finished.emit(annotated, stats)
        except Exception as e:
            self.error.emit(str(e))


class PCBBoardDetector(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PCB缺陷检测系统")
        self.setGeometry(100, 100, 1300, 850)

        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                padding: 6px;
                border-radius: 4px;
                background-color: #e0e0e0;
            }
            QPushButton:hover {
                background-color: #c0c0c0;
            }
            QPushButton#detectBtn {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton#detectBtn:hover {
                background-color: #45a049;
            }
            QTextEdit {
                border: 1px solid #ccc;
                border-radius: 4px;
                font-family: Consolas;
                font-size: 11pt;
            }
        """)

        self.model = None
        self.current_image = None
        self.current_result_image = None
        self.image_path = None
        self.detect_thread = None

        self.init_ui()
        self.load_default_model()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(10)

        left_panel = self.create_left_panel()
        right_panel = self.create_right_panel()

        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel, 1)

    def create_left_panel(self):
        panel = QWidget()
        panel.setFixedWidth(300)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)

        layout.addWidget(self.create_model_group())
        layout.addWidget(self.create_param_group())
        layout.addWidget(self.create_file_group())

        layout.addStretch()
        return panel

    def create_model_group(self):
        group = QGroupBox("模型状态")
        layout = QVBoxLayout(group)

        self.model_label = QLabel("未加载模型")
        self.model_label.setStyleSheet("color: red; font-weight: bold; font-size: 12pt;")
        self.model_label.setAlignment(Qt.AlignCenter)
        self.model_label.setMinimumHeight(50)
        layout.addWidget(self.model_label)

        select_model_btn = QPushButton("选择模型文件")
        select_model_btn.clicked.connect(self.select_model_file)
        layout.addWidget(select_model_btn)

        self.model_path_label = QLabel("未选择")
        self.model_path_label.setStyleSheet("color: gray; font-size: 9pt;")
        self.model_path_label.setWordWrap(True)
        layout.addWidget(self.model_path_label)

        return group

    def create_param_group(self):
        group = QGroupBox("检测参数")
        layout = QGridLayout(group)

        layout.addWidget(QLabel("置信度阈值:"), 0, 0)
        self.conf_threshold = QDoubleSpinBox()
        self.conf_threshold.setRange(0.1, 0.9)
        self.conf_threshold.setValue(0.5)
        self.conf_threshold.setSingleStep(0.05)
        layout.addWidget(self.conf_threshold, 0, 1)

        layout.addWidget(QLabel("IOU阈值:"), 1, 0)
        self.iou_threshold = QDoubleSpinBox()
        self.iou_threshold.setRange(0.1, 0.9)
        self.iou_threshold.setValue(0.45)
        self.iou_threshold.setSingleStep(0.05)
        layout.addWidget(self.iou_threshold, 1, 1)

        layout.addWidget(QLabel("图像尺寸:"), 2, 0)
        self.imgsz_spin = QSpinBox()
        self.imgsz_spin.setRange(320, 1280)
        self.imgsz_spin.setValue(640)
        self.imgsz_spin.setSingleStep(32)
        layout.addWidget(self.imgsz_spin, 2, 1)

        self.show_labels_cb = QCheckBox("显示标签")
        self.show_labels_cb.setChecked(True)
        layout.addWidget(self.show_labels_cb, 3, 0, 1, 2)

        self.show_conf_cb = QCheckBox("显示置信度")
        self.show_conf_cb.setChecked(True)
        layout.addWidget(self.show_conf_cb, 4, 0, 1, 2)

        return group

    def create_file_group(self):
        group = QGroupBox("文件操作")
        layout = QVBoxLayout(group)

        open_img_btn = QPushButton("打开图片")
        open_img_btn.clicked.connect(self.open_image)
        layout.addWidget(open_img_btn)

        open_folder_btn = QPushButton("打开文件夹")
        open_folder_btn.clicked.connect(self.open_folder)
        layout.addWidget(open_folder_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        detect_btn = QPushButton("开始检测")
        detect_btn.setObjectName("detectBtn")
        detect_btn.clicked.connect(self.detect)
        layout.addWidget(detect_btn)

        save_btn = QPushButton("保存结果")
        save_btn.clicked.connect(self.save_result)
        layout.addWidget(save_btn)

        return group

    def create_right_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # 图片显示区域（缩小）
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("""
            border: 2px solid #ccc;
            border-radius: 8px;
            background-color: #2b2b2b;
            min-height: 350px;
            max-height: 350px;
        """)
        self.image_label.setText("等待加载图片...")
        layout.addWidget(self.image_label)

        # 检测统计区域（放大）
        stats_group = QGroupBox("检测统计")
        stats_layout = QVBoxLayout(stats_group)
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.stats_text.setMinimumHeight(180)
        self.stats_text.setMaximumHeight(200)
        # 设置文本不换行，但可以自动换行显示内容
        self.stats_text.setLineWrapMode(QTextEdit.WidgetWidth)
        stats_layout.addWidget(self.stats_text)
        layout.addWidget(stats_group)

        # 检测详情区域（放大）
        detail_group = QGroupBox("检测详情")
        detail_layout = QVBoxLayout(detail_group)
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setMinimumHeight(150)
        self.detail_text.setMaximumHeight(180)
        # 设置文本不换行，但可以自动换行显示内容
        self.detail_text.setLineWrapMode(QTextEdit.WidgetWidth)
        detail_layout.addWidget(self.detail_text)
        layout.addWidget(detail_group)

        # 状态栏
        status_frame = QFrame()
        status_layout = QHBoxLayout(status_frame)

        self.status_label = QLabel("就绪")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()

        self.info_label = QLabel("")
        status_layout.addWidget(self.info_label)

        layout.addWidget(status_frame)

        return panel

    def select_model_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择YOLO模型文件", "", "模型文件 (*.pt);;所有文件 (*)"
        )
        if file_path:
            self.model_path_label.setText(os.path.basename(file_path))
            self.model_path_label.setStyleSheet("color: green; font-size: 9pt;")
            self.load_model(file_path)

    def load_default_model(self):
        default_paths = [
            "runs/detect/train/weights/best.pt",
            "runs/detect/train/weights/last.pt",
            "yolov8n.pt"
        ]

        for path in default_paths:
            if os.path.exists(path):
                self.model_path_label.setText(os.path.basename(path))
                self.model_path_label.setStyleSheet("color: green; font-size: 9pt;")
                self.load_model(path)
                return

        self.model_path_label.setText("未找到默认模型，请手动选择")
        self.model_path_label.setStyleSheet("color: red; font-size: 9pt;")

    def load_model(self, model_path):
        try:
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"模型文件不存在: {model_path}")

            self.model = YOLO(model_path)
            self.model_label.setText(f"已加载\n{os.path.basename(model_path)}")
            self.model_label.setStyleSheet("color: green; font-weight: bold; font-size: 12pt;")
            self.status_label.setText(f"模型加载成功: {os.path.basename(model_path)}")
            self.log_message(f"模型加载成功: {model_path}")

        except Exception as e:
            self.model_label.setText("加载失败")
            self.model_label.setStyleSheet("color: red; font-weight: bold;")
            self.status_label.setText("模型加载失败")
            self.log_message(f"模型加载失败: {str(e)}", error=True)
            QMessageBox.critical(self, "错误", f"模型加载失败:\n{str(e)}")

    def open_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "", "图片文件 (*.jpg *.jpeg *.png *.bmp)"
        )
        if file_path:
            self.image_path = file_path
            self.current_image = cv2.imread(self.image_path)
            if self.current_image is None:
                QMessageBox.warning(self, "错误", f"无法读取图片:\n{self.image_path}")
                return
            self.display_image(self.current_image)
            self.status_label.setText(f"已加载: {os.path.basename(file_path)}")
            self.log_message(f"已加载图片: {file_path}")
            self.stats_text.clear()
            self.detail_text.clear()
            if self.current_image is not None:
                self.info_label.setText(f"图片尺寸: {self.current_image.shape[1]}x{self.current_image.shape[0]}")

    def open_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "选择图片文件夹")
        if folder_path:
            image_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
            image_count = sum(1 for f in os.listdir(folder_path)
                              if f.lower().endswith(image_extensions))
            self.status_label.setText(f"已加载文件夹: {folder_path} ({image_count} 张图片)")
            self.log_message(f"已加载文件夹: {folder_path}, 共{image_count}张图片")
            QMessageBox.information(self, "提示",
                                    f"文件夹中有 {image_count} 张图片\n请点击\"打开图片\"选择具体图片进行检测")

    def display_image(self, image):
        if image is None:
            return

        if len(image.shape) == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image

        label_size = self.image_label.size()
        if label_size.width() <= 1 or label_size.height() <= 1:
            label_size = self.image_label.sizeHint()

        h, w = image_rgb.shape[:2]
        scale = min(label_size.width() / w, label_size.height() / h)
        new_w = int(w * scale)
        new_h = int(h * scale)

        if new_w > 0 and new_h > 0:
            display_img = cv2.resize(image_rgb, (new_w, new_h))
            bytes_per_line = 3 * new_w
            qimage = QImage(display_img.data, new_w, new_h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qimage)
            self.image_label.setPixmap(pixmap)

    def log_message(self, message, error=False):
        prefix = "[错误]" if error else "[系统]"
        self.detail_text.append(f"{prefix} {message}")
        scrollbar = self.detail_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def detect(self):
        if self.current_image is None:
            QMessageBox.warning(self, "提示", "请先加载图片")
            return

        if self.model is None:
            QMessageBox.warning(self, "提示", "请先加载模型")
            return

        self.set_detect_buttons_enabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.status_label.setText("正在检测...")
        self.log_message("开始检测...")

        conf = self.conf_threshold.value()
        iou = self.iou_threshold.value()
        imgsz = self.imgsz_spin.value()
        show_labels = self.show_labels_cb.isChecked()
        show_conf = self.show_conf_cb.isChecked()

        self.log_message(f"检测参数: 置信度={conf}, IOU={iou}, 图像尺寸={imgsz}")

        self.detect_thread = DetectThread(
            self.model, self.current_image, conf, iou, imgsz, show_labels, show_conf
        )
        self.detect_thread.progress.connect(self.on_detect_progress)
        self.detect_thread.finished.connect(self.on_detect_finished)
        self.detect_thread.error.connect(self.on_detect_error)
        self.detect_thread.start()

    def on_detect_progress(self, message):
        self.status_label.setText(message)

    def on_detect_finished(self, annotated_image, stats):
        self.current_result_image = annotated_image
        self.display_image(annotated_image)
        self.stats_text.clear()
        self.stats_text.append(stats)
        self.status_label.setText("检测完成")
        self.log_message("检测完成")
        self.set_detect_buttons_enabled(True)
        self.progress_bar.setVisible(False)

    def on_detect_error(self, error_msg):
        self.status_label.setText("检测失败")
        self.log_message(f"检测失败: {error_msg}", error=True)
        QMessageBox.critical(self, "错误", f"检测失败:\n{error_msg}")
        self.set_detect_buttons_enabled(True)
        self.progress_bar.setVisible(False)

    def set_detect_buttons_enabled(self, enabled):
        for widget in self.findChildren(QPushButton):
            if widget.text() in ["开始检测", "选择模型文件", "打开图片", "打开文件夹", "保存结果"]:
                widget.setEnabled(enabled)

    def save_result(self):
        if self.current_result_image is None:
            QMessageBox.warning(self, "提示", "没有检测结果，请先进行检测")
            return

        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存结果",
                f"detection_result_{os.path.basename(self.image_path)}",
                "图片文件 (*.jpg *.png)"
            )
            if file_path:
                cv2.imwrite(file_path, self.current_result_image)
                self.status_label.setText(f"结果已保存: {file_path}")
                self.log_message(f"结果已保存: {file_path}")
                QMessageBox.information(self, "成功", f"检测结果已保存至:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败:\n{str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    window = PCBBoardDetector()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()