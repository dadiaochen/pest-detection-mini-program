# 害虫识别项目部署文档

## 1. 文档目标

这份文档面向你当前仓库里的项目，目标是回答 3 个问题：

1. 这个项目上线时推荐怎么部署
2. 需要租什么配置的服务器
3. 按什么步骤把 Spring Boot、FastAPI、MySQL、Nginx 跑起来

当前项目后端实际由两部分组成：

- Spring Boot：负责业务接口、文件上传、知识库、用户、识别结果入库
- FastAPI：负责图像预处理和目标检测推理

因此，服务器部署时你要考虑的不只是 Java，还要同时考虑：

- Java 17 运行环境
- Python 运行环境
- MySQL 数据库
- PyTorch / OpenCV / 模型权重
- 图片上传目录和静态资源访问

## 2. 项目当前架构

推荐部署架构如下：

```text
User / Mini Program / Frontend
          |
        Nginx
          |
   -------------------
   |                 |
Spring Boot      FastAPI
   |                 |
   ------ MySQL ------
```

推荐原因：

- Spring Boot 和 FastAPI 已经在代码里分工明确
- 当前 `application.yml` 里已经默认采用 `fastapi` 推理模式
- 这种方式比 Java 直接拉起 Python 脚本更稳定，更适合服务器长期运行

## 3. 租服务器建议

## 3.1 先说结论

如果你只是做课程设计、答辩、低并发演示：

- 可以租 1 台通用型 Linux 服务器
- 推荐 `4 vCPU / 16 GB RAM / 100 GB SSD`
- 这种配置适合低频访问和演示，但如果算法走 CPU 推理，识别速度会偏慢

如果你想让识别速度明显更稳定，准备给真实用户用：

- 推荐带 GPU 的服务器
- 推荐至少 `1 张 NVIDIA T4 16 GB` 级别的 GPU
- 最省事的方式是租 1 台单机 GPU 服务器，把 Spring Boot、FastAPI、MySQL 都放在一起

如果你想兼顾性能和稳定性：

- 推荐把“业务服务”和“算法服务”拆开
- 业务服务用通用型 ECS
- 算法服务用 GPU ECS
- MySQL 最好单独托管到云数据库，或者至少不要和 GPU 推理抢资源

## 3.2 推荐配置表

| 场景 | 推荐方案 | 服务器建议 | 适合情况 |
| --- | --- | --- | --- |
| 演示 / 答辩 / 内网试用 | 单机 CPU | 1 台 `4C16G`，100GB SSD | 预算最低，能跑通全流程 |
| 小规模上线，想省事 | 单机 GPU | 1 台 `8C32G + 1*T4 16GB`，100GB SSD | 一个服务器部署全部组件，最简单 |
| 小规模正式上线 | 分离部署 | 业务机 `4C16G` + 算法机 `4C15/31G + 1*T4` + MySQL | 更稳，后续扩展方便 |

## 3.3 云服务器规格怎么选

基于阿里云当前官方文档，可以参考下面两类规格：

### 通用型实例

阿里云 ECS `g7` 系列中：

- `ecs.g7.xlarge` 为 `4 vCPU / 16 GiB`
- `ecs.g7.2xlarge` 为 `8 vCPU / 32 GiB`

这类实例适合：

- Spring Boot
- Nginx
- MySQL
- 低并发 CPU 推理

### GPU 推理实例

阿里云 `gn6i` 系列文档明确写到它适用于 AI inference，且使用 `NVIDIA T4`。

其中常见规格有：

- `ecs.gn6i-c4g1.xlarge`：`4 vCPU / 15 GiB / 1 * NVIDIA T4 16 GB`
- `ecs.gn6i-c8g1.2xlarge`：`8 vCPU / 31 GiB / 1 * NVIDIA T4 16 GB`

对你这个项目来说：

- 如果算法机单独部署，`ecs.gn6i-c4g1.xlarge` 就够用
- 如果想单机同时跑 Java、Python、MySQL，建议直接上 `ecs.gn6i-c8g1.2xlarge`

## 3.4 我对你项目的具体建议

### 方案 A：预算最省，适合答辩

- 1 台 Linux 服务器
- `4 vCPU / 16 GB / 100 GB SSD / 5 Mbps`
- Ubuntu 22.04
- 同机部署 Nginx、MySQL、Spring Boot、FastAPI

优点：

- 成本最低
- 部署最简单

缺点：

- 如果不带 GPU，识别速度会比较慢
- Java、MySQL、PyTorch 都会争抢 CPU 和内存

### 方案 B：我最推荐，适合小规模上线

- 业务机：`4 vCPU / 16 GB / 100 GB SSD`
- 算法机：`4 vCPU / 15 GB / 1*T4 16GB`
- MySQL：云数据库 MySQL，或者先放在业务机上

优点：

- 业务接口和推理服务分开，稳定性更好
- 算法升级或重启不会把 Java 接口一起带挂
- 后面扩容更方便

缺点：

- 比单机多一台机器
- 部署配置略多

### 方案 C：单机 GPU，简单且效果最好

- 1 台 `8 vCPU / 31 GB / 1*T4 16GB / 100 GB SSD`

适合：

- 你不想维护多台机器
- 但又希望识别速度别太慢

这是“最省运维成本”的生产前期方案。

## 4. 上线前必须注意的代码配置

你这个项目目前是可以本地跑的，但直接搬到 Linux 服务器会遇到几个非常具体的问题。

## 4.1 当前代码里有 Windows 路径

当前配置和代码里存在 Windows 风格路径：

- [src/main/resources/application.yml](src/main/resources/application.yml)
- [src/main/java/com/example/pests/controller/PreprocessController.java](src/main/java/com/example/pests/controller/PreprocessController.java)
- [src/main/java/com/example/pests/service/impl/DetectionServiceImpl.java](src/main/java/com/example/pests/service/impl/DetectionServiceImpl.java)

具体包括：

- `app.upload-dir: E:\project_code\...`
- `my.images.realpath: E:\project_code\...`
- `DEFAULT_PYTHON_CMD = "D:\\soft\\conda\\envs\\yolosip\\python.exe"`
- `DEFAULT_PYTHON_EXEC = "D:\\soft\\conda\\python.exe"`

这意味着：

- 不能直接按当前配置部署到 Linux
- 必须改成 Linux 路径，或者单独提供 `application-prod.yml`

## 4.2 当前更推荐走 FastAPI 推理模式

`application.yml` 里现在是：

```yaml
app:
  inference:
    mode: fastapi
```

这是对服务器部署更友好的模式，因为：

- Java 只负责通过 HTTP 调 FastAPI
- 不依赖 Java 进程直接拉 Python 子进程
- 避免 Linux 上再处理 Python 路径和 `GBK` 输出读取问题

结论：

- 服务器部署推荐继续使用 `fastapi` 模式
- 不推荐在 Linux 生产环境优先使用 `process` 模式

## 4.3 CORS 目前只允许本地前端

[src/main/java/com/example/pests/config/WebConfig.java](src/main/java/com/example/pests/config/WebConfig.java) 里当前只允许：

```java
.allowedOrigins("http://localhost:8080")
```

如果你部署成真实域名，比如：

- `https://api.example.com`
- `https://www.example.com`

那就需要把允许来源改成你的线上前端地址。

## 4.4 数据库配置需要换成服务器配置

当前数据库配置是：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/pest
    username: root
    password:
```

上线后你至少要做这些事：

- 设置正式数据库密码
- 建立正式数据库
- 如果数据库不在本机，把 `localhost` 改成数据库内网地址

## 4.5 上传目录和静态图片目录要分开规划

建议把服务器目录统一规划成：

```text
/opt/pests/app
/opt/pests/logs
/data/pests/uploads
/data/pests/images
/opt/pests/algorithm/weights
```

其中：

- `/data/pests/uploads`：识别上传的原始图片
- `/data/pests/images`：头像、知识库图片、静态展示图片
- `/opt/pests/algorithm/weights`：模型权重

## 5. 推荐部署方式

## 5.1 最推荐的线上方式

Linux + systemd + Nginx + venv + Maven 打包

为什么推荐这个方式：

- 适合你当前代码结构
- 不需要先补 Dockerfile
- 排错容易
- 学校答辩、课程项目和小规模正式环境都够用

## 5.2 操作系统建议

推荐：

- Ubuntu 22.04 LTS

原因：

- Java、Python、Nginx、MySQL 文档多
- GPU 机器上也比较常见
- 阿里云官方示例中也使用 Ubuntu 22.04 创建 `gn6i` GPU 实例，并支持自动安装 GPU Driver

## 6. 部署步骤

以下步骤默认基于 Ubuntu 22.04。

## 6.1 购买服务器与安全组

如果单机部署：

- 购买 1 台 Linux 云服务器

如果分离部署：

- 购买 1 台业务机
- 购买 1 台算法机
- 准备 1 个 MySQL 实例或自建 MySQL

安全组建议：

- `22`：只允许你的办公 IP SSH 登录
- `80`：对外开放
- `443`：对外开放
- `3306`：不要对公网开放
- `8081`：不要对公网开放
- `8000`：不要对公网开放，只有业务机能访问算法机时再放内网

## 6.2 安装基础软件

```bash
sudo apt update
sudo apt install -y nginx git unzip curl wget vim build-essential
sudo apt install -y openjdk-17-jdk python3 python3-venv python3-pip mysql-server
```

检查版本：

```bash
java -version
python3 --version
mysql --version
nginx -v
```

## 6.3 创建项目目录

```bash
sudo mkdir -p /opt/pests/app
sudo mkdir -p /opt/pests/logs
sudo mkdir -p /data/pests/uploads
sudo mkdir -p /data/pests/images
sudo mkdir -p /opt/pests/algorithm/weights
sudo chown -R $USER:$USER /opt/pests /data/pests
```

## 6.4 上传项目代码和模型权重

把你的项目代码上传到：

```text
/opt/pests/app
```

建议结构保持类似：

```text
/opt/pests/app
  ├─ src
  ├─ algorithm
  ├─ pom.xml
  ├─ mvnw
  └─ ...
```

模型权重文件建议放在：

```text
/opt/pests/app/algorithm/weights/Epoch200-Total_Loss8.7340.pth
```

你当前权重文件大小约为 `215 MB`，因此磁盘不要配太小；如果后续识别结果图、用户上传图会长期保存，建议至少 `100 GB SSD` 起步。

## 6.5 配置 MySQL

登录 MySQL：

```bash
sudo mysql
```

创建数据库与用户：

```sql
CREATE DATABASE pest DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'pest_user'@'%' IDENTIFIED BY 'ReplaceWithStrongPassword';
GRANT ALL PRIVILEGES ON pest.* TO 'pest_user'@'%';
FLUSH PRIVILEGES;
```

如果 MySQL 与 Spring Boot 在同一台机器上，也建议不要继续直接用 `root`。

## 6.6 创建生产配置文件

建议新增一个生产配置文件，比如：

```text
/opt/pests/app/src/main/resources/application-prod.yml
```

示例内容如下：

```yaml
server:
  port: 8081

spring:
  datasource:
    url: jdbc:mysql://127.0.0.1:3306/pest?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai
    username: pest_user
    password: ReplaceWithStrongPassword
    driver-class-name: com.mysql.cj.jdbc.Driver
  jpa:
    hibernate:
      ddl-auto: update
    show-sql: false
  servlet:
    multipart:
      max-file-size: 10MB
      max-request-size: 20MB

logging:
  level:
    com.example.pests: INFO
    org.hibernate.SQL: WARN

app:
  upload-dir: /data/pests/uploads
  inference:
    mode: fastapi
    fastapi-base-url: http://127.0.0.1:8000
    predict-path: /predict
    preprocess-path: /preprocess
    connect-timeout-ms: 3000
    read-timeout-ms: 120000
    python-exec: /usr/bin/python3

my:
  images:
    realpath: /data/pests/images
    serverpath: /images
```

说明：

- 如果 FastAPI 单独部署在另一台服务器，把 `fastapi-base-url` 改成算法机内网地址
- 如果是第一次部署，`ddl-auto: update` 可以先保留
- 运行稳定后，建议改成更保守的策略，比如 `validate`

## 6.7 构建 Spring Boot

```bash
cd /opt/pests/app
chmod +x mvnw
./mvnw -DskipTests package
```

构建完成后，Jar 通常会在：

```text
/opt/pests/app/target/pests-0.0.1-SNAPSHOT.jar
```

## 6.8 安装 Python 依赖

```bash
cd /opt/pests/app
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r algorithm/requirements.txt
```

如果你租的是 GPU 服务器：

- 优先使用云厂商提供的“自动安装 GPU 驱动 / CUDA”的镜像或选项
- 这样会比手工装 CUDA 稳定很多

## 6.9 启动 FastAPI 进行测试

```bash
cd /opt/pests/app
source .venv/bin/activate
uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000
```

本机测试：

```bash
curl http://127.0.0.1:8000/health
```

如果返回 `status: ok` 或能看到模型状态信息，说明算法服务已基本可用。

## 6.10 启动 Spring Boot 进行测试

```bash
cd /opt/pests/app
java -jar target/pests-0.0.1-SNAPSHOT.jar --spring.profiles.active=prod
```

本机测试：

```bash
curl http://127.0.0.1:8081/status
```

## 6.11 配置 systemd 守护进程

### FastAPI 服务

创建文件：

```text
/etc/systemd/system/pests-fastapi.service
```

内容示例：

```ini
[Unit]
Description=Pests FastAPI Service
After=network.target

[Service]
User=root
WorkingDirectory=/opt/pests/app
Environment=PEST_MODEL_PATH=/opt/pests/app/algorithm/weights/Epoch200-Total_Loss8.7340.pth
ExecStart=/opt/pests/app/.venv/bin/uvicorn algorithm.fastapi_service:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### Spring Boot 服务

创建文件：

```text
/etc/systemd/system/pests-spring.service
```

内容示例：

```ini
[Unit]
Description=Pests Spring Boot Service
After=network.target mysql.service pests-fastapi.service

[Service]
User=root
WorkingDirectory=/opt/pests/app
ExecStart=/usr/bin/java -jar /opt/pests/app/target/pests-0.0.1-SNAPSHOT.jar --spring.profiles.active=prod
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

加载并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable pests-fastapi
sudo systemctl enable pests-spring
sudo systemctl start pests-fastapi
sudo systemctl start pests-spring
```

查看状态：

```bash
sudo systemctl status pests-fastapi
sudo systemctl status pests-spring
```

查看日志：

```bash
journalctl -u pests-fastapi -f
journalctl -u pests-spring -f
```

## 6.12 配置 Nginx 反向代理

创建配置：

```text
/etc/nginx/sites-available/pests.conf
```

示例配置：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 20m;

    location / {
        proxy_pass http://127.0.0.1:8081;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /images/ {
        alias /data/pests/images/;
        access_log off;
        expires 7d;
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/pests.conf /etc/nginx/sites-enabled/pests.conf
sudo nginx -t
sudo systemctl reload nginx
```

如果你的前端不是静态站点，而是微信小程序或其他客户端：

- 也可以只让 Nginx 暴露 `/api/` 接口
- 但保留 `/images/` 静态访问通常很有必要

## 6.13 HTTPS

如果你有域名，推荐上线前加 HTTPS：

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 7. 验证清单

部署完成后，至少验证下面这些地址：

### Spring Boot

- `http://127.0.0.1:8081/status`
- `http://127.0.0.1:8081/api/search?keyword=test`
- `http://127.0.0.1:8081/api/knowledge/tree`

### FastAPI

- `http://127.0.0.1:8000/health`

### Nginx 对外

- `http://your-domain.com/status`
- `http://your-domain.com/api/knowledge/tree`
- `http://your-domain.com/images/default-pest.jpg`

## 8. 正式上线前的建议

## 8.1 数据库尽量不要长期和应用混在一起

如果只是答辩或测试：

- 单机 MySQL 没问题

如果准备长期运行：

- 更推荐用云数据库 MySQL
- 这样备份、监控、恢复会轻松很多

## 8.2 不建议把 8081 和 8000 直接暴露公网

更推荐：

- 外网只开放 `80/443`
- Spring Boot 和 FastAPI 只监听内网或本机回环地址

## 8.3 当前项目有几个上线前建议优化点

1. 统一返回体格式
2. 补全真正可用的认证鉴权方案
3. 把硬编码 Windows 默认路径改成纯配置项
4. 把 CORS 改成环境化配置
5. 给识别历史补查询接口

## 8.4 日志与备份

建议至少做这几件事：

- 定期备份 MySQL
- 定期备份 `/data/pests/images`
- 定期清理 `/data/pests/uploads`
- 监控 CPU、内存、磁盘
- GPU 机器再加上 GPU 使用率监控

## 9. 推荐最终方案

如果你现在就准备上线，我给你的优先级建议是：

### 预算紧，先跑通

- 1 台 `4C16G 100GB SSD` Linux 服务器
- 单机部署
- 继续使用 `fastapi` 推理模式

### 预算中等，效果更好

- 1 台业务机 `4C16G`
- 1 台算法机 `1*T4 16GB`
- MySQL 放业务机或云数据库

### 想简单又想快

- 1 台 `8C31/32G + 1*T4 16GB`
- Nginx + Spring Boot + MySQL + FastAPI 全放一台

这三种里，如果只选一个，我最推荐你：

- 小程序/课程项目：先上 `4C16G`
- 真要给别人用：直接上 `带 T4 的 GPU 机器`

## 10. 参考资料

以下是我这次写部署建议时核对过的官方资料：

- Alibaba Cloud ECS g7 general-purpose instance family:
  https://www.alibabacloud.com/help/en/ecs/user-guide/general-purpose-instance-families
- Alibaba Cloud ECS instance families overview, including `gn6i`:
  https://www.alibabacloud.com/help/en/ecs/user-guide/overview-of-instance-families
- Alibaba Cloud Elastic GPU Service scenarios for AI inference:
  https://www.alibabacloud.com/help/en/egs/scenarios-2
- Alibaba Cloud example showing `ecs.gn6i-c4g1.xlarge` with Ubuntu 22.04 and auto-install GPU driver:
  https://www.alibabacloud.com/help/doc-detail/2862483.html

