# algorithm

这个目录保存的是项目中和“推理识别”直接相关的最小算法代码，不包含训练集、训练脚本、评估结果和虚拟环境。

当前保留内容：

- `api_predict.py`：识别推理入口，供 Java 后端调用
- `image_pre.py`：图像预处理脚本，负责透视变换和增强
- `yolo.py`：推理封装
- `nets/`：推理所需网络结构
- `utils/`：推理所需工具函数
- `model_data/`：类别和 anchors 配置

没有上传的内容：

- 训练数据集
- 训练脚本
- 评估输出目录
- 虚拟环境
- 大模型权重文件

## 权重说明

为了避免仓库过大，模型权重没有上传到 Git 仓库。

默认代码会尝试读取：

```text
algorithm/weights/Epoch200-Total_Loss8.7340.pth
```

你可以任选一种方式提供权重：

1. 将权重文件放到 `algorithm/weights/` 目录
2. 设置环境变量 `PEST_MODEL_PATH`

可配置的推理环境变量：

| 变量 | 说明 |
| --- | --- |
| `PEST_MODEL_PATH` | 模型权重路径 |
| `PEST_BACKBONE` | `yolo.py` 中注册的 backbone 名称，默认 `effnetv2s_nose_dhead` |
| `PEST_CLASSES_PATH` | 类别文件路径 |
| `PEST_ANCHORS_PATH` | anchors 文件路径 |
| `PEST_DETECTION_CONFIDENCE` | 置信度阈值 |
| `PEST_DETECTION_IOU` | NMS IoU 阈值 |

## 推荐目录

```text
algorithm
├─api_predict.py
├─image_pre.py
├─yolo.py
├─requirements.txt
├─weights
│  └─README.md
├─model_data
├─nets
└─utils
```
