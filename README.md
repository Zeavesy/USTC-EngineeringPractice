# 智能家居水果检测系统

基于 YOLOv11n 微调模型的水果蔬菜智能检测系统，支持上传图片自动识别 63 类水果蔬菜、统计数量、库存不足时自动发出下单示意，并提供 SQLite 持久化的检测历史与阈值配置。

---

## 模块关系总览

```
                         ┌──────────────────────────┐
                         │    templates/index.html   │
                         │      (前端单页面应用)       │
                         │  上传 · 结果 · 阈值 · 历史  │
                         └────────────┬─────────────┘
                                      │ HTTP (fetch)
                         ┌────────────▼─────────────┐
                         │        app.py             │
                         │      (Flask 路由层)        │
                         │  /   /upload  /history    │
                         │       /config             │
                         └──┬────────┬────────┬─────┘
                            │        │        │
              ┌─────────────▼┐ ┌─────▼────┐ ┌▼──────────┐
              │  detector.py │ │alerter.py│ │   db.py    │
              │  (YOLO 检测)  │ │ (告警判断) │ │  (持久化)   │
              │              │ │          │ │            │
              │ YOLOv11n     │ │ 阈值比较  │ │  SQLite    │
              │ 63类推理     │ │ 下单示意  │ │  记录/查询   │
              └──────┬───────┘ └─────┬────┘ └─────┬──────┘
                     │               │            │
                     ▼               ▼            ▼
              ┌──────────┐   ┌──────────┐   ┌──────────┐
              │ best.pt  │   │order.py  │   │detection │
              │ (模型权重) │   │ (下单接口) │   │  .db     │
              └──────────┘   │ 预留占位  │   │(数据库文件)│
                             └─────┬────┘   └──────────┘
                                   │
                             ┌─────▼─────┐
                             │camera.py  │
                             │(摄像头接口)│
                             │ 预留占位   │
                             └───────────┘

                    ┌──────────────┐
                    │  config.py   │
                    │  (全局配置)   │
                    │ 模型 · 类别   │
                    │ 阈值 · 路径   │
                    └──────────────┘
                            ▲
              detector / alerter / db / app 均依赖 config
```

**数据流：**
1. 用户上传图片 → `app.py` 保存文件
2. `app.py` → `detector.py` 进行 YOLO 推理，返回 `{类别: 数量}`
3. `app.py` → `alerter.py` 比较数量与阈值，生成告警
4. `app.py` → `db.py` 将检测结果 + 告警写入 SQLite
5. 结果 JSON 返回前端渲染，前端可随时查询 `/history`

---

## 项目结构

```
工程实践/
├── app.py                         # Flask 主入口
├── config.py                      # 全局配置
├── detector.py                    # YOLO 检测核心
├── alerter.py                     # 告警模块
├── db.py                          # SQLite 持久化层
├── order.py                       # 电商下单接口 (预留)
├── camera.py                      # 摄像头接口 (预留)
├── requirements.txt               # Python 依赖 (系统运行)
├── best.pt                        # YOLOv11n 微调权重 (63 类)
├── detection.db                   # SQLite 数据库 (自动生成)
│
├── templates/
│   └── index.html                 # 前端页面
│
├── static/
│   └── uploads/                   # 上传图片存放
│
├── FT/                            # 模型微调
│   ├── train.py                   # 微调脚本 (RTX 4060)
│   ├── requirements.txt           # 微调环境依赖
│   └── FT_result/                 # 训练产物 (曲线/矩阵/样本)
│
├── 说明手册/                       # 工程文档
│   ├── 1.软件需求分析说明书.md
│   ├── 2.概要设计说明书.md
│   ├── 3.详细设计说明书.md
│   └── 4.用户使用手册.md
│
├── 使用示例图/                     # 系统运行截图
├── 智能家居果蔬检测系统_完整版.pptx  # 项目展示 PPT
└── README.md                      # 本文件
```

---

## 各模块说明

### `app.py` — 主入口

Flask Web 应用，定义 4 个路由：

| 路由 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 渲染前端页面，注入类别列表、阈值、历史记录 |
| `/upload` | POST | 接收图片 → 检测 → 告警 → 入库，返回 JSON |
| `/history` | GET | 返回最近 10 次检测记录 |
| `/config` | POST | 接收 JSON 更新阈值，写入 SQLite |

启动时自动初始化数据库建表，模型懒加载（首次检测时加载 `best.pt`）。

### `config.py` — 全局配置

- `MODEL_NAME = "best.pt"` — 模型权重文件
- `SUPPORTED_FRUITS` — 63 类水果蔬菜中英文映射（键名与模型输出一致）
- `DEFAULT_THRESHOLD = 0` — 默认库存阈值
- `DATABASE` — SQLite 数据库路径
- `UPLOAD_FOLDER` — 上传文件目录

### `detector.py` — 检测核心

- 单例加载 YOLO 模型
- `detect(image_path, supported_fruits)` 返回 `{class_name: count}`，仅统计配置中启用的类别

### `alerter.py` — 告警模块

- 遍历所有类别，比较检测数量与阈值
- 低于阈值时调用 `OrderInterface.place_order()`，捕获 `NotImplementedError` 降级为 `print()` 日志

### `db.py` — 持久化层

Flask `g` + 原生 `sqlite3`，WAL 模式，零额外依赖。三张表：

| 表名 | 用途 |
|------|------|
| `detection_log` | 检测记录（文件名、时间） |
| `detection_detail` | 每类水果的数量、阈值、是否触发告警 |
| `config` | 用户配置（各类别阈值） |

### `order.py` / `camera.py` — 预留接口

抽象类 `OrderInterface` / `CameraInterface`，方法均抛出 `NotImplementedError`。

### `templates/index.html` — 前端

- 拖拽/点击上传 + 预览
- 检测结果表格（按数量降序，含进度条）
- 阈值滑块面板（保存后持久化）
- 下单消息面板（汇总弹窗 + 历史列表）
- 检测历史列表

---

## 快速开始

### 环境要求

- Python 3.10+
- `best.pt` 已放入项目根目录

### 安装 & 启动

```bash
pip install -r requirements.txt
python app.py
```

浏览器访问 **http://127.0.0.1:5000**。

### 使用

1. 上传水果/蔬菜图片（PNG / JPG / BMP / WebP）
2. 查看检测结果（按数量降序排列）
3. 调整阈值并保存
4. 数量低于阈值时弹窗提示，详情记录在"下单消息"面板
5. 侧边栏查看检测历史

---

## 模型微调 (FT/)

`FT/train.py` 为 YOLOv11n 微调脚本，适用于 **RTX 4060 (8GB VRAM)** + CUDA 12.x 环境。

```bash
# 训练环境
pip install -r FT/requirements.txt

# 获取数据集
git clone --depth=1 https://github.com/henningheyen/Fruits-And-Vegetables-Detection-Dataset.git

# 启动微调
python FT/train.py --data "./Fruits-And-Vegetables-Detection-Dataset/LVIS_Fruits_And_Vegetables/data.yaml"
```

训练产物保存在 `FT/FT_result/`，包含损失/mAP 曲线、混淆矩阵、验证样本等。

---

## 依赖

```
flask>=3.0
ultralytics>=8.2.0
opencv-python>=4.8
pillow>=10.0
```

---

## 文档索引

| 文档 | 说明 |
|------|------|
| `说明手册/1.软件需求分析说明书.md` | 需求分析 |
| `说明手册/2.概要设计说明书.md` | 概要设计 |
| `说明手册/3.详细设计说明书.md` | 详细设计 |
| `说明手册/4.用户使用手册.md` | 使用说明 |
| `智能家居果蔬检测系统_完整版.pptx` | 项目汇报 PPT |
| `使用示例图/` | 系统运行截图 |
