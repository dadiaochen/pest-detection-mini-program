# 害虫识别小程序

农业害虫识别小程序项目，包含微信小程序前端、Spring Boot 后端和 FastAPI/PyTorch 推理服务。项目用于完成害虫知识库浏览、分类树查询、图片上传、图像预处理、目标检测推理和识别结果保存。

> 详细本地配置、数据库索引说明和模型替换步骤见 [本地开发与交接说明](docs/LOCAL_DEVELOPMENT.md)。

## Features

- 害虫知识库检索与详情展示
- 目、科、属、种分类树浏览
- 图片上传、预处理和静态资源访问
- Spring Boot 调用 FastAPI 完成模型推理
- 识别结果入库保存
- uni-app 微信小程序前端
- 模型权重、图片资产和运行产物默认不进入仓库

## Architecture

```mermaid
flowchart LR
    A["WeChat Mini Program<br/>uni-app / Vue 3"] --> B["Spring Boot API<br/>users / knowledge / identify"]
    B --> C["FastAPI Inference Service<br/>preprocess / predict"]
    C --> D["PyTorch YOLO Model"]
    B --> E["MySQL<br/>users / taxonomy / pests / detections"]
    B --> F["Local Static Assets<br/>images / uploads"]
```

## Tech Stack

| Layer | Stack |
| --- | --- |
| Frontend | uni-app, Vue 3, Vite |
| Backend | Java 17, Spring Boot 3.4.2, Spring MVC, Spring Data JPA |
| Database | MySQL |
| Inference | Python, FastAPI, PyTorch, OpenCV |
| Build | Maven Wrapper, npm |

## Repository Layout

```text
.
├─src/                         # Spring Boot backend
├─algorithm/                   # FastAPI and model inference code
│  ├─nets/                     # Network definitions
│  ├─utils/                    # YOLO decode and utility code
│  ├─model_data/               # Class names and anchors
│  └─weights/README.md         # Weight placement notes
├─pest_front/                  # uni-app mini-program frontend
├─docs/LOCAL_DEVELOPMENT.md    # Local setup and handover notes
├─sql.txt                      # MySQL schema, indexes, and seed data
└─pom.xml
```

## Quick Start

### Backend

```powershell
git clone https://github.com/dadiaochen/pest-detection-mini-program.git
cd pest-detection-mini-program
.\mvnw.cmd spring-boot:run
```

Default backend URL:

```text
http://localhost:8081
```

### Database

```sql
CREATE DATABASE pest DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pest;
source sql.txt;
```

Datasource settings can be overridden with environment variables:

```powershell
$env:SPRING_DATASOURCE_URL = "jdbc:mysql://localhost:3306/pest"
$env:SPRING_DATASOURCE_USERNAME = "root"
$env:SPRING_DATASOURCE_PASSWORD = "your-password"
```

### Inference Service

```powershell
python -m pip install -r requirements.txt
python -m uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

### Mini Program

```powershell
cd pest_front
npm install
npm run dev:mp-weixin
```

## Model And Asset Policy

This repository intentionally excludes large or private runtime assets:

- model weights such as `*.pth`, `*.pt`, `*.onnx`, `*.engine`
- backend static images under `src/main/resources/static/images/`
- frontend image assets under `pest_front/src/static/`
- generated outputs such as `target/`, `var/`, `node_modules/`, `dist/`
- packaged archives such as `pests_soft_copyright_clean_*`

Place local weights under `algorithm/weights/`, or set:

```powershell
$env:PEST_MODEL_PATH = "D:\models\your-model.pth"
```

## Model Replacement

The inference service can be switched through environment variables:

| Variable | Purpose |
| --- | --- |
| `PEST_MODEL_PATH` | Model weight path |
| `PEST_BACKBONE` | Backbone key registered in `algorithm/yolo.py` |
| `PEST_CLASSES_PATH` | Class names file |
| `PEST_ANCHORS_PATH` | Anchors file |
| `PEST_DETECTION_CONFIDENCE` | Confidence threshold |
| `PEST_DETECTION_IOU` | NMS IoU threshold |

For example, to connect an improved YOLOv26-based network, add its `YoloBody` implementation under `algorithm/nets/`, register it in `algorithm/yolo.py`, then start FastAPI with the corresponding `PEST_BACKBONE` and `PEST_MODEL_PATH`.

## Documentation

- [Local development and handover](docs/LOCAL_DEVELOPMENT.md)
- [API documentation](API_DOCUMENTATION.md)
- [Deployment guide](DEPLOYMENT_GUIDE.md)
- [Environment requirements](ENVIRONMENT_REQUIREMENTS.md)
- [FastAPI quick start](algorithm/FASTAPI_QUICKSTART.md)

## License

See [LICENSE](LICENSE).
