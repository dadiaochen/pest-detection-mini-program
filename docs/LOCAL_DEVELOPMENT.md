# 本地开发与交接说明

这是一个面向农业害虫识别场景的端到端项目，包含 Spring Boot 后端、FastAPI/PyTorch 推理服务，以及基于 uni-app 的微信小程序前端。项目支持用户登录、害虫知识库查询、分类树展示、图片上传预处理、模型推理和识别结果保存。

## 项目结构

| 模块 | 目录 | 说明 |
| --- | --- | --- |
| 后端服务 | `src/` | Spring Boot 3.4.2，提供用户、知识库、分类树、文件上传和识别接口 |
| 算法服务 | `algorithm/` | FastAPI + PyTorch，负责图像预处理和害虫检测推理 |
| 小程序前端 | `pest_front/` | uni-app + Vue 3，适配微信小程序开发流程 |
| 数据库脚本 | `sql.txt` | MySQL 表结构、索引和示例数据 |

## 不上传的本地资源

为了避免泄露数据和让仓库过大，以下内容默认不会提交到 GitHub：

- 模型权重：`algorithm/weights/*.pth`、`*.pt`、`*.onnx`、`*.engine` 等
- 后端静态图片：`src/main/resources/static/images/*`、`src/main/resources/static/banner.jpg`
- 前端图片资源：`pest_front/src/static/*`、`pest_front/assets-archive/`
- 运行产物：`target/`、`var/`、`logs/`、`pest_front/node_modules/`、`pest_front/dist/`
- 版权/发布压缩包：`pests_soft_copyright_clean_*`

需要本地运行时，把图片和权重放回对应目录，或在配置文件/环境变量里指向自己的资源路径。

## 快速启动

### 1. 后端

确保本机已安装 JDK 17，并在项目根目录运行：

```powershell
cd E:\project_code\pests\pests
.\mvnw.cmd spring-boot:run
```

后端默认地址：

```text
http://localhost:8081
```

主要配置文件：

```text
src/main/resources/application.yml
```

### 2. 数据库

项目默认连接本机 MySQL：

```yaml
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:mysql://localhost:3306/pest}
    username: ${SPRING_DATASOURCE_USERNAME:root}
    password: ${SPRING_DATASOURCE_PASSWORD:}
```

初始化数据库：

```sql
CREATE DATABASE pest DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pest;
source E:/project_code/pests/pests/sql.txt;
```

### 3. 算法服务

安装 Python 依赖：

```powershell
python -m pip install -r requirements.txt
```

启动 FastAPI：

```powershell
python -m uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000
```

健康检查：

```text
http://127.0.0.1:8000/health
```

### 4. 前端

```powershell
cd pest_front
npm install
npm run dev:mp-weixin
```

前端接口地址在 `pest_front/src/apis/config.js`、`pest_front/src/apis/http.js` 等文件中配置。

## 数据库优化记录

本次已在 `sql.txt` 和 JPA 实体中补充常用查询索引：

- `taxonomy(parent_id)`、`taxonomy(parent_id, level)`、`taxonomy(level, depth)`：优化分类树根节点和子节点查询。
- `pest(species_id)`：优化物种详情到害虫详情的关联查询。
- `pest(name)`、`pest(scientific_name)`：支持名称/学名的精确或前缀查询。
- `images(type, object_id)`、`images(uploader_id, upload_date)`：优化图片按对象和上传者查询。
- `detection_result(user_id, detection_time)`：优化用户识别历史按时间倒序查询。
- `detection_result(algorithm, detection_time)`：优化按模型/算法统计识别记录。

注意：当前 `PestRepository.searchByKeyword` 使用的是 `LIKE '%keyword%'` 模糊搜索，普通 B-tree 索引通常不能有效命中。如果害虫知识库规模变大，建议改为 MySQL `FULLTEXT`，中文场景可评估 `ngram` parser，或迁移到 Elasticsearch/OpenSearch。

还建议继续优化分类树接口：当前树结构会递归查询每个节点，数据量大时容易形成 N+1 查询。可以一次性读取全部分类节点，再在内存中按 `parent_id` 组装树。

## 如何替换接入模型

当前链路是：

```text
小程序 -> Spring Boot /api/identify -> FastAPI /predict -> algorithm/yolo.py -> nets/YoloBody + 权重
```

后端默认通过 HTTP 调用 FastAPI：

```yaml
app:
  inference:
    mode: ${PEST_INFERENCE_MODE:fastapi}
    fastapi-base-url: ${PEST_FASTAPI_BASE_URL:http://127.0.0.1:8000}
```

生产环境至少应设置：

```powershell
$env:SPRING_DATASOURCE_PASSWORD = "your-db-password"
$env:PEST_JWT_SECRET = "replace-with-a-long-random-secret"
$env:PEST_UPLOAD_DIR = "D:\pest\uploads"
```

算法服务支持这些环境变量：

| 变量 | 说明 |
| --- | --- |
| `PEST_MODEL_PATH` | 模型权重路径 |
| `PEST_BACKBONE` | `algorithm/yolo.py` 中注册的 backbone 名称 |
| `PEST_CLASSES_PATH` | 类别文件路径 |
| `PEST_ANCHORS_PATH` | anchors 文件路径 |
| `PEST_DETECTION_CONFIDENCE` | 置信度阈值 |
| `PEST_DETECTION_IOU` | NMS IoU 阈值 |

### 示例：换成基于 YOLOv26 改进的网络

假设你的网络文件是 `algorithm/nets/yolov26_pest.py`，权重是 `D:\models\yolov26_pest_best.pth`：

1. 在 `algorithm/nets/yolov26_pest.py` 中提供和当前推理封装兼容的 `YoloBody`。
2. 如果类别或 anchors 变化，更新 `algorithm/model_data/pests_classes.txt` 和 `algorithm/model_data/yolo_anchors.txt`，或使用环境变量指向新文件。
3. 在 `algorithm/yolo.py` 的 `backbone_modules` 中注册：

```python
backbone_modules = {
    "effnetv2s_nose_dhead": "yolo4_effnetv2s_nose_dhead",
    "yolov26_pest": "yolov26_pest",
}
```

4. 启动 FastAPI 前设置环境变量：

```powershell
$env:PEST_BACKBONE = "yolov26_pest"
$env:PEST_MODEL_PATH = "D:\models\yolov26_pest_best.pth"
$env:PEST_CLASSES_PATH = "E:\project_code\pests\pests\algorithm\model_data\pests_classes.txt"
$env:PEST_ANCHORS_PATH = "E:\project_code\pests\pests\algorithm\model_data\yolo_anchors.txt"
python -m uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000
```

5. 访问 `/health`，确认 `backbone`、`model_path`、`model_loaded` 正常。

如果 YOLOv26 改进网络的输出格式和当前 `YOLO.detect_image()` 不一致，需要在 `algorithm/yolo.py` 中适配 decode/NMS 部分，保证 `/predict` 最终仍返回：

```json
[
  {
    "category": "害虫名称",
    "confidence": 0.95,
    "bbox": [10, 20, 120, 160]
  }
]
```

## 发布到 GitHub 的建议

不要直接把已有 Gitee 历史完整推到 GitHub，因为旧提交里已经跟踪过静态图片。建议使用干净导出仓库，只提交当前源码、配置、脚本和文档，不带历史图片/权重/运行产物。

发布前检查：

```powershell
git status --short
git ls-files | rg "(static/images|src/static|algorithm/weights|\\.pth$|\\.pt$|\\.onnx$|\\.jpg$|\\.png$|target/|node_modules|var/)"
```

第二条命令理想情况下只应看到说明文件，例如 `algorithm/weights/README.md`、`src/main/resources/static/images/README.md`、`pest_front/src/static/README.md`。

## 常用地址

| 服务 | 地址 |
| --- | --- |
| Spring Boot | `http://localhost:8081` |
| FastAPI | `http://127.0.0.1:8000` |
| FastAPI 健康检查 | `http://127.0.0.1:8000/health` |
| Swagger UI | `http://localhost:8081/swagger-ui/` |

> 当前项目使用 Spring Boot 3 + Springfox 3，Swagger 页面可能存在兼容性风险；接口说明可优先参考 `API_DOCUMENTATION.md`。
