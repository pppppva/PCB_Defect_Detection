import os
import shutil

# 路径配置
DEEPPCB_ROOT = r"D:\Desktop\Project\Python_Project\DeepPCB-master\PCBData"  # 输入数据集的地址
OUTPUT_ROOT = r"D:\Desktop\Project\Python_Project\PCB_Defect_Detection\pcb_dataset" #输出yolo格式的地址

print("=" * 60)
print("DeepPCB 数据集转换工具")
print("=" * 60)

# 检查数据集目录
print(f"\n1. 检查数据集目录: {DEEPPCB_ROOT}")
if not os.path.exists(DEEPPCB_ROOT):
    print(f"   错误: 目录不存在")
    exit(1)
print(f"   目录存在")

# 创建输出目录
print(f"\n2. 创建输出目录: {OUTPUT_ROOT}")
os.makedirs(os.path.join(OUTPUT_ROOT, "images", "train"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_ROOT, "images", "val"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_ROOT, "labels", "train"), exist_ok=True)
os.makedirs(os.path.join(OUTPUT_ROOT, "labels", "val"), exist_ok=True)
print(f"   输出目录已创建")

# 类别映射
class_mapping = {
    1: 0,  # open
    2: 1,  # short
    3: 2,  # mousebite
    4: 3,  # spur
    5: 4,  # copper
    6: 5,  # pin-hole
}


def convert_annotation(txt_path, img_width=640, img_height=640):
    """将原始标注转换为YOLO格式"""
    yolo_labels = []

    if not os.path.exists(txt_path):
        return yolo_labels

    with open(txt_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            parts = line.split()
            if len(parts) != 5:
                continue

            x1, y1, x2, y2, class_id = map(int, parts)

            x_center = ((x1 + x2) / 2) / img_width
            y_center = ((y1 + y2) / 2) / img_height
            width = (x2 - x1) / img_width
            height = (y2 - y1) / img_height

            yolo_class = class_mapping.get(class_id)
            if yolo_class is not None:
                yolo_labels.append(f"{yolo_class} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")

    return yolo_labels


def process_split(split_file, split_name):
    """处理训练集或测试集"""
    split_path = os.path.join(DEEPPCB_ROOT, split_file)

    print(f"\n处理 {split_name} 集...")
    print(f"文件: {split_path}")

    if not os.path.exists(split_path):
        print(f"   错误: 文件不存在")
        return 0, 0

    with open(split_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    print(f"   共 {len(lines)} 条记录")

    success_count = 0
    fail_count = 0

    for idx, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        if len(parts) != 2:
            continue

        img_rel, txt_rel = parts

        # 修改图片路径：添加 _test
        img_dir = os.path.dirname(img_rel)
        img_name = os.path.basename(img_rel)
        img_name_no_ext = os.path.splitext(img_name)[0]
        img_name_test = img_name_no_ext + "_test.jpg"
        img_rel_fixed = os.path.join(img_dir, img_name_test).replace('\\', '/')

        img_path = os.path.join(DEEPPCB_ROOT, img_rel_fixed.replace('/', os.sep))
        txt_path = os.path.join(DEEPPCB_ROOT, txt_rel.replace('/', os.sep))

        if not os.path.exists(img_path):
            fail_count += 1
            if fail_count <= 10:
                print(f"   跳过: 图片不存在 - {img_rel_fixed}")
            continue

        if not os.path.exists(txt_path):
            fail_count += 1
            if fail_count <= 10:
                print(f"   跳过: 标注不存在 - {txt_rel}")
            continue

        img_name_final = os.path.basename(img_path)

        # 复制图片
        dest_img_dir = os.path.join(OUTPUT_ROOT, "images", split_name)
        dest_img_path = os.path.join(dest_img_dir, img_name_final)
        shutil.copy2(img_path, dest_img_path)

        # 转换标注
        yolo_labels = convert_annotation(txt_path)

        # 保存标注
        dest_label_dir = os.path.join(OUTPUT_ROOT, "labels", split_name)
        label_name = img_name_final.replace('.jpg', '.txt')
        dest_label_path = os.path.join(dest_label_dir, label_name)

        with open(dest_label_path, 'w') as f_out:
            f_out.write('\n'.join(yolo_labels))

        success_count += 1

        if (idx + 1) % 100 == 0:
            print(f"   进度: {idx + 1}/{len(lines)}  ({success_count} 成功, {fail_count} 失败)")

    print(f"\n   {split_name} 集完成: {success_count} 成功, {fail_count} 失败")
    return success_count, fail_count


# 查找数据集划分文件
print(f"\n3. 查找数据集划分文件...")
txt_files = [f for f in os.listdir(DEEPPCB_ROOT) if f.endswith('.txt')]
print(f"   找到的 txt 文件: {txt_files}")

train_file = None
test_file = None

for file in txt_files:
    if 'train' in file.lower():
        train_file = file
    elif 'test' in file.lower():
        test_file = file

print(f"\n   训练集文件: {train_file}")
print(f"   测试集文件: {test_file}")

print("\n" + "=" * 60)
print("开始转换数据集...")
print("=" * 60)

total_train = 0
total_val = 0

if train_file:
    train_success, train_fail = process_split(train_file, "train")
    total_train = train_success

if test_file and test_file != train_file:
    val_success, val_fail = process_split(test_file, "val")
    total_val = val_success

print("\n" + "=" * 60)
print("转换完成")
print("=" * 60)

print(f"\n数据统计:")
print(f"  训练集: {total_train} 张图片")
print(f"  验证集: {total_val} 张图片")
print(f"  总计: {total_train + total_val} 张图片")

print(f"\n输出目录: {OUTPUT_ROOT}")
for split in ['train', 'val']:
    img_dir = os.path.join(OUTPUT_ROOT, "images", split)
    label_dir = os.path.join(OUTPUT_ROOT, "labels", split)
    if os.path.exists(img_dir):
        img_count = len([f for f in os.listdir(img_dir) if f.endswith('.jpg')])
        label_count = len([f for f in os.listdir(label_dir) if f.endswith('.txt')])
        print(f"  {split}: {img_count} 张图片, {label_count} 个标注文件")

# 创建 dataset.yaml 文件
print(f"\n创建数据集配置文件...")
output_path_normalized = OUTPUT_ROOT.replace('\\', '/')
yaml_content = f"""# DeepPCB Dataset for YOLOv8
path: {output_path_normalized}
train: images/train
val: images/val

nc: 6
names: ['open', 'short', 'mousebite', 'spur', 'copper', 'pin-hole']
"""

yaml_path = os.path.join(OUTPUT_ROOT, "pcb.yaml")
with open(yaml_path, 'w', encoding='utf-8') as f:
    f.write(yaml_content)

print(f"   配置文件已保存: {yaml_path}")
print("\n" + "=" * 60)
print("所有操作完成")