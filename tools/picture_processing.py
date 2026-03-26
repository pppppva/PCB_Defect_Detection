import cv2
import numpy as np
import os

# ===================== 配置你的路径 =====================
input_path = r"./source_images/01.jpg"              # 替换为你的PCB照片路径（暂定）
output_no_silk_path = r"./source_images/02.jpg"     # 去丝印后的中间图
output_binary_path = r"./source_images/03.jpg"      # 最终干净线路图
# =====================================================

# 1. 读取图片
if not os.path.exists(input_path):
    print(f"❌ 找不到文件：{input_path}")
    exit(1)
img = cv2.imread(input_path)
if img is None:
    print("❌ 图片读取失败")
    exit(1)

# -------------------------- 步骤1：用HSV精准提取白色丝印 --------------------------
# 转为HSV颜色空间（更适合颜色分类）
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# 白色丝印的HSV范围：低饱和度 + 高亮度（可微调）
lower_white = np.array([0, 0, 200], dtype=np.uint8)
upper_white = np.array([180, 30, 255], dtype=np.uint8)

# 生成丝印掩码
silk_mask = cv2.inRange(hsv, lower_white, upper_white)

# 形态学膨胀：让掩码覆盖完整丝印（避免漏过细线条）
kernel_silk = np.ones((5, 5), np.uint8)  # 更大的核，确保覆盖所有丝印
silk_mask_dilated = cv2.dilate(silk_mask, kernel_silk, iterations=2)

# -------------------------- 步骤2：用绿色基材颜色填充丝印区域 --------------------------
# 提取绿色基材区域（非丝印、非焊盘）
green_mask = cv2.inRange(hsv, np.array([35, 40, 40]), np.array([85, 255, 255]))
green_pixels = img[green_mask == 255]
if len(green_pixels) > 0:
    green_avg = np.mean(green_pixels, axis=0).astype(np.uint8)  # 计算绿色基材平均颜色
else:
    green_avg = [0, 128, 0]  # 默认绿色

# 填充丝印区域为基材绿色（避免填白色破坏后续二值化）
img_no_silk = img.copy()
img_no_silk[silk_mask_dilated == 255] = green_avg

# 保存去丝印后的中间图
cv2.imwrite(output_no_silk_path, img_no_silk)
print(f"✅ 已彻底去除丝印，中间图保存至：{output_no_silk_path}")

# -------------------------- 步骤3：提取干净线路 --------------------------
# 转为灰度图
gray_no_silk = cv2.cvtColor(img_no_silk, cv2.COLOR_BGR2GRAY)

# 强去噪
blur = cv2.GaussianBlur(gray_no_silk, (7, 7), 0)

# 大津阈值二值化（自动找最佳阈值，反二值化：线路→黑，背景→白）
_, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

# 形态学优化：闭运算（填充小孔）+ 开运算（消除小噪点）
kernel = np.ones((3, 3), np.uint8)
closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel, iterations=2)

# 过滤极小连通域（清除残留噪点）
num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(opened, connectivity=8)
min_area = 150  # 过滤面积<150的噪点
for i in range(1, num_labels):
    if stats[i, cv2.CC_STAT_AREA] < min_area:
        opened[labels == i] = 0

# 保存最终线路图
cv2.imwrite(output_binary_path, opened)
print(f"✅ 最终干净线路图保存至：{output_binary_path}")

# 预览结果
cv2.imshow("去丝印后", img_no_silk)
cv2.imshow("最终线路图", opened)
cv2.waitKey(0)
cv2.destroyAllWindows()