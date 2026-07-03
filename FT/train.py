"""YOLOv11n 水果检测微调脚本

用法:
    python train.py                          # 需要先放好数据集并指定 --data
    python train.py --data ./data/data.yaml
    python train.py --model yolo11s.pt --epochs 80
"""

import argparse
import os
import sys
from pathlib import Path

from ultralytics import YOLO


def parse_args():
    parser = argparse.ArgumentParser(description="YOLOv11 水果检测微调")
    parser.add_argument(
        "--data", type=str, default="./data/data.yaml",
        help="数据集 yaml 路径 (默认: ./data/data.yaml)"
    )
    parser.add_argument(
        "--model", type=str, default="./yolo11n.pt",
        help="基础模型 (默认: yolo11n.pt, 可选: yolo11s.pt / yolo11m.pt)"
    )
    parser.add_argument(
        "--epochs", type=int, default=50,
        help="训练轮数 (默认: 50)"
    )
    parser.add_argument(
        "--batch", type=int, default=16,
        help="批次大小 (默认: 16, RTX 4060 8G 可用 16~24)"
    )
    parser.add_argument(
        "--imgsz", type=int, default=640,
        help="输入图像尺寸 (默认: 640)"
    )
    parser.add_argument(
        "--name", type=str, default="fruit_detector_ft",
        help="输出名称 (结果保存在 runs/detect/<name>)"
    )
    parser.add_argument(
        "--device", type=str, default="0",
        help="训练设备 (默认: 0 即第一块 GPU, cpu 表示 CPU)"
    )
    return parser.parse_args()


def verify_cuda():
    import torch
    if torch.cuda.is_available():
        name = torch.cuda.get_device_name(0)
        vram = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
        print(f"✓ CUDA 可用: {name} ({vram:.1f} GB VRAM)")
        return True
    else:
        print("✗ CUDA 不可用, 将使用 CPU 训练 (极慢)")
        return False


def main():
    args = parse_args()
    verify_cuda()

    if not Path(args.data).exists():
        print(f"错误: 数据集配置文件不存在: {args.data}")
        print("请先按 README.md 中的指引下载数据集并放置到 FT/data/ 目录下.")
        sys.exit(1)

    print(f"数据集配置: {args.data}")
    print(f"基础模型: {args.model}")
    print(f"训练配置: {args.epochs} epochs, batch={args.batch}, imgsz={args.imgsz}")

    model = YOLO(args.model)

    results = model.train(
        data=args.data,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device=args.device,
        name=args.name,
        patience=10,
        save=True,
        save_period=5,
        plots=True,
        val=True,
        workers=4,
        amp=True,
        cos_lr=True,
        warmup_epochs=2,
        weight_decay=0.0005,
    )

    best_pt = Path(results.save_dir) / "weights" / "best.pt"
    if best_pt.exists():
        print(f"\n微调完成! 最佳模型: {best_pt}")
        print(f"训练曲线及详细结果见: {results.save_dir}")
    else:
        print(f"\n训练完成, 结果目录: {results.save_dir}")


if __name__ == "__main__":
    main()
