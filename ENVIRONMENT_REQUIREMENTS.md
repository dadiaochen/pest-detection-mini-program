# 害虫识别项目环境配置需求文档

## 1. 文档目标

本文档用于说明本项目在本地开发、联调测试和服务器部署时需要准备哪些环境，以及各环境变量、配置文件、服务端口应如何设置。

项目由三部分组成：

- Spring Boot 后端：负责用户、知识库、分类树、文件上传、识别记录入库和对外 API。
- FastAPI 算法服务：负责图像预处理和害虫识别推理。
- uni-app 前端：负责微信小程序端页面、拍照上传、识别结果展示和知识库查询。

## 2. 环境总览

| 模块 | 目录 | 主要技术 | 默认端口 |
| --- | --- | --- | --- |
| 后端服务 | `src/` | Java 17、Spring Boot 3.4.2、Spring Data JPA、MySQL | `8081` |
| 算法服务 | `algorithm/` | Python、FastAPI、PyTorch、OpenCV | `8000` |
| 小程序前端 | `pest_front/` | uni-app、Vue 3、Vite | 由 uni-app 开发工具决定 |
| 数据库 | `sql.txt`、`src/main/resources/db/migration/data.sql` | MySQL | `3306` |

推荐启动顺序：

1. 启动 MySQL，并准备 `pest` 数据库。
2. 启动 FastAPI 算法服务。
3. 启动 Spring Boot 后端服务。
4. 启动 uni-app 前端或微信开发者工具预览。

## 3. 本地开发环境要求

### 3.1 基础软件

| 软件 | 推荐要求 | 用途 |
| --- | --- | --- |
| JDK | 17 | 运行和构建 Spring Boot 后端 |
| Maven | 可使用项目自带 `mvnw.cmd` / `mvnw` | 后端依赖安装与打包 |
| MySQL | 8.x 或兼容版本 | 存储用户、害虫知识库、识别结果 |
| Python | 3.10 或 3.11 | 运行算法推理和 FastAPI 服务 |
| pip / venv / conda | 任意一种虚拟环境方案 | 隔离 Python 依赖 |
| Node.js | 18+ | 安装和运行 uni-app 前端依赖 |
| npm | 随 Node.js 安装 | 前端依赖管理 |
| 微信开发者工具 | 按小程序开发需要安装 | 预览和调试微信小程序 |

### 3.2 Python 依赖

Python 依赖文件位于项目根目录：

```text
requirements.txt
```

当前主要依赖包括：

- `numpy`
- `Pillow`
- `opencv-python`
- `torch`
- `torchvision`
- `rembg`
- `fastapi`
- `uvicorn`
- `python-multipart`

建议使用独立虚拟环境安装，避免污染系统 Python。

## 4. 数据库配置要求

### 4.1 创建数据库

本地 MySQL 中需要创建数据库：

```sql
CREATE DATABASE pest DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

如果希望单独创建业务用户，可参考：

```sql
CREATE USER 'pest_user'@'localhost' IDENTIFIED BY 'ReplaceWithStrongPassword';
GRANT ALL PRIVILEGES ON pest.* TO 'pest_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4.2 初始化数据

仓库中有两份可参考的数据文件：

- `sql.txt`：数据库表结构和示例数据。
- `src/main/resources/db/migration/data.sql`：项目资源目录中的初始化数据。

当前项目未显式配置 Flyway 或 Liquibase 自动迁移，首次运行前建议手动确认数据库表结构和基础数据是否已经导入。

### 4.3 后端数据库连接

配置文件位置：

```text
src/main/resources/application.yml
```

需要重点配置：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/pest
    username: root
    password:
```

本地开发可以临时使用 `root`，但测试环境和生产环境建议使用单独数据库账号，并设置强密码。

## 5. 后端环境配置

### 5.1 关键配置项

`src/main/resources/application.yml` 中需要关注以下配置：

```yaml
server:
  port: 8081

spring:
  datasource:
    url: jdbc:mysql://localhost:3306/pest
    username: root
    password:
  servlet:
    multipart:
      max-file-size: 10MB
      max-request-size: 20MB

app:
  upload-dir: 'E:\project_code\pests\pests\var\www\pest\images'
  inference:
    mode: fastapi
    fastapi-base-url: http://127.0.0.1:8000
    predict-path: /predict
    preprocess-path: /preprocess

my:
  images:
    realpath: 'E:\project_code\pests\pests\src\main\resources\static\images'
    serverpath: /images
```

说明：

- `server.port`：Spring Boot 后端端口，默认 `8081`。
- `spring.datasource.*`：MySQL 连接信息。
- `spring.servlet.multipart.*`：上传文件大小限制。
- `app.upload-dir`：识别图片上传保存目录。
- `app.inference.mode`：推理模式，推荐使用 `fastapi`。
- `app.inference.fastapi-base-url`：FastAPI 算法服务地址。
- `my.images.realpath`：静态图片真实目录。
- `my.images.serverpath`：静态图片访问前缀。

### 5.2 路径配置要求

当前默认配置包含 Windows 本地绝对路径：

```text
E:\project_code\pests\pests\...
```

如果换到其他电脑或 Linux 服务器，需要同步修改：

- `app.upload-dir`
- `my.images.realpath`
- 可能写在代码或前端中的本地服务地址

Linux 服务器可参考：

```yaml
app:
  upload-dir: /data/pests/uploads

my:
  images:
    realpath: /data/pests/images
    serverpath: /images
```

### 5.3 CORS 配置要求

当前后端 CORS 主要允许：

```text
http://localhost:8080
```

相关代码位置：

- `src/main/java/com/example/pests/config/SecurityConfig.java`
- `src/main/java/com/example/pests/config/WebConfig.java`
- `src/main/java/com/example/pests/PestApplication.java`

如果前端运行地址或线上域名发生变化，需要同步修改允许来源。例如：

```text
http://localhost:5173
https://your-domain.com
https://api.your-domain.com
```

## 6. 算法服务环境配置

### 6.1 模型权重要求

算法默认读取模型权重：

```text
algorithm/weights/Epoch200-Total_Loss8.7340.pth
```

如果权重文件放在其他位置，需要设置环境变量：

Windows PowerShell：

```powershell
$env:PEST_MODEL_PATH="E:\your_model_path\Epoch200-Total_Loss8.7340.pth"
```

Linux/macOS：

```bash
export PEST_MODEL_PATH=/opt/pests/algorithm/weights/Epoch200-Total_Loss8.7340.pth
```

### 6.2 安装算法依赖

推荐在项目根目录创建虚拟环境：

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Linux/macOS：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6.3 启动 FastAPI 服务

从项目根目录启动：

```bash
uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000 --reload
```

也可以进入 `algorithm/` 目录启动：

```bash
cd algorithm
uvicorn fastapi_service:app --host 127.0.0.1 --port 8000 --reload
```

健康检查地址：

```text
http://127.0.0.1:8000/health
```

## 7. 前端环境配置

### 7.1 安装依赖

```bash
cd pest_front
npm install
```

### 7.2 本地启动

微信小程序：

```bash
npm run dev:mp-weixin
```

H5 调试：

```bash
npm run dev:h5
```

### 7.3 后端地址配置

当前前端中有多个本地后端地址：

```text
http://127.0.0.1:8081
```

主要位置包括：

- `pest_front/src/apis/http.js`
- `pest_front/src/apis/auth.js`
- `pest_front/src/pages/identify/identify.vue`
- `pest_front/src/pages/result/result.vue`

如果后端地址变化，需要统一修改这些位置。建议后续将 `BASE_URL` 抽成单独环境配置，避免多处硬编码。

## 8. 本地完整启动流程

### 8.1 启动数据库

确认 MySQL 已运行，并且存在 `pest` 数据库。

### 8.2 启动算法服务

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000 --reload
```

Linux/macOS：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000 --reload
```

访问：

```text
http://127.0.0.1:8000/health
```

### 8.3 启动后端

Windows：

```powershell
.\mvnw.cmd spring-boot:run
```

Linux/macOS：

```bash
./mvnw spring-boot:run
```

访问：

```text
http://localhost:8081/status
```

### 8.4 启动前端

```bash
cd pest_front
npm install
npm run dev:mp-weixin
```

然后使用微信开发者工具打开编译产物进行调试。

## 9. 生产环境配置建议

### 9.1 推荐目录

```text
/opt/pests/app
/opt/pests/logs
/data/pests/uploads
/data/pests/images
/opt/pests/app/algorithm/weights
```

### 9.2 推荐配置文件

建议新增生产配置文件：

```text
src/main/resources/application-prod.yml
```

示例：

```yaml
server:
  port: 8081

spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:3306/pest?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai
    username: pest_user
    password: ReplaceWithStrongPassword
  jpa:
    hibernate:
      ddl-auto: update
    show-sql: false

app:
  upload-dir: /data/pests/uploads
  inference:
    mode: fastapi
    fastapi-base-url: http://127.0.0.1:8000
    predict-path: /predict
    preprocess-path: /preprocess

my:
  images:
    realpath: /data/pests/images
    serverpath: /images
```

启动时指定：

```bash
java -jar target/pests-0.0.1-SNAPSHOT.jar --spring.profiles.active=prod
```

### 9.3 端口开放建议

| 端口 | 服务 | 建议 |
| --- | --- | --- |
| `22` | SSH | 只允许可信 IP 访问 |
| `80` / `443` | Nginx | 对外开放 |
| `8081` | Spring Boot | 不建议直接暴露公网 |
| `8000` | FastAPI | 不建议直接暴露公网 |
| `3306` | MySQL | 不建议暴露公网 |

正式上线建议使用 Nginx 反向代理到 Spring Boot，FastAPI 仅允许后端服务访问。

## 10. 验收检查清单

环境配置完成后，至少确认以下内容：

- `java -version` 显示 JDK 17。
- `python --version` 或 `python3 --version` 可用。
- MySQL 中存在 `pest` 数据库。
- `algorithm/weights/` 中存在模型权重，或已配置 `PEST_MODEL_PATH`。
- `http://127.0.0.1:8000/health` 可访问。
- `http://localhost:8081/status` 可访问。
- 前端请求地址指向当前后端地址。
- 上传目录和静态图片目录存在，且后端进程有读写权限。
- CORS 中允许当前前端来源。

## 11. 常见问题

### 11.1 后端启动失败，提示数据库连接失败

检查：

- MySQL 是否已启动。
- `pest` 数据库是否存在。
- `spring.datasource.username` 和 `spring.datasource.password` 是否正确。
- MySQL 端口是否为 `3306`。

### 11.2 识别接口失败，提示算法服务不可用

检查：

- FastAPI 是否已启动。
- `app.inference.mode` 是否为 `fastapi`。
- `app.inference.fastapi-base-url` 是否为当前算法服务地址。
- 模型权重是否存在。

### 11.3 图片无法访问

检查：

- `my.images.realpath` 是否指向真实图片目录。
- `my.images.serverpath` 是否为 `/images`。
- 后端是否有读取图片目录的权限。
- 访问路径是否为 `http://localhost:8081/images/文件名`。

### 11.4 小程序请求失败

检查：

- 前端 `BASE_URL` 是否正确。
- 后端 CORS 是否允许当前前端来源。
- 微信开发者工具是否关闭或正确配置合法域名校验。
- 真机调试时不能继续使用电脑本机的 `127.0.0.1`，需要改成局域网 IP 或线上域名。
