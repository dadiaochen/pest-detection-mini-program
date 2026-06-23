# 害虫识别项目接口文档

## 1. 文档说明

- 项目名称：`pests`
- 后端技术栈：Spring Boot 3.4.2 + Spring MVC + Spring Data JPA + MySQL
- 算法服务：FastAPI
- Spring Boot 默认地址：`http://localhost:8081`
- FastAPI 默认地址：`http://127.0.0.1:8000`
- 文档生成依据：当前仓库控制器、服务实现、配置文件与算法服务代码

## 2. 服务入口

### 2.1 Spring Boot 服务

- Base URL：`http://localhost:8081`
- 端口来源：[src/main/resources/application.yml](src/main/resources/application.yml)

### 2.2 FastAPI 算法服务

- Base URL：`http://127.0.0.1:8000`
- 端口来源：[algorithm/FASTAPI_QUICKSTART.md](algorithm/FASTAPI_QUICKSTART.md)

### 2.3 Swagger 说明

项目中已存在 Springfox Swagger 配置：

- Swagger UI：`http://localhost:8081/swagger-ui/`
- Swagger JSON：`http://localhost:8081/v2/api-docs`

说明：

- 代码中已配置 Swagger，但项目当前使用 Spring Boot 3 + Springfox 3，存在兼容性风险。
- 如果 Swagger 页面无法正常打开，请以本文档为准，或后续切换到 `springdoc-openapi`。

## 3. 统一约定

### 3.1 Content-Type

- JSON 请求：`application/json`
- 文件上传：`multipart/form-data`
- 部分接口直接返回纯文本：`text/plain`

### 3.2 文件上传限制

来自 `application.yml` 的配置：

- 单文件最大：`10MB`
- 单次请求最大：`20MB`

### 3.3 当前项目的响应格式并不完全统一

项目里同时存在两种 `ApiResponse`：

#### 格式 A：`com.example.pests.dto.ApiResponse<T>`

用于 `AuthController`、`IdentifyController`、`SearchController`、全局异常处理。

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {}
}
```

#### 格式 B：`com.example.pests.util.ApiResponse<T>`

用于 `KnowledgeController`。

```json
{
  "code": 200,
  "message": "操作成功",
  "data": {}
}
```

#### 其他格式

- `UserController` 直接返回实体或分页对象，不包裹 `ApiResponse`
- `TaxonomyController` 直接返回实体或列表，不包裹 `ApiResponse`
- `FileController` 直接返回字符串
- `PreprocessController` 直接返回字符串
- `HomeController` 直接返回字符串

## 4. 权限与鉴权说明

基于当前代码实现，权限状态如下：

- `/api/auth/**` 允许匿名访问
- `/images/**` 允许匿名访问
- `/api/knowledge/**` 允许匿名访问
- `/api/**` 在 `SecurityConfig` 中整体被放行

需要特别注意：

- `UserController` 和 `TaxonomyController` 中存在 `@PreAuthorize("hasRole('ADMIN')")` 注解
- 但项目当前未看到 `@EnableMethodSecurity`，因此这些方法级权限在运行时可能不会真正生效
- `/api/auth/updatebyuser` 在安全配置中被标记为 `authenticated()`
- 但当前项目没有看到完整的 JWT 下发与认证过滤器实现，实际联调时可能需要补充认证方案

结论：

- 下面文档中会同时标注“代码设计权限”和“当前实现备注”

## 5. 接口总览

| 模块 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 首页 | GET | `/` | 首页欢迎语 |
| 首页 | GET | `/status` | 系统状态 |
| 认证 | POST | `/api/auth/login` | 用户登录 |
| 认证 | POST | `/api/auth/register` | 用户注册 |
| 认证 | POST | `/api/auth/uploadavatar` | 上传头像 |
| 认证 | POST | `/api/auth/updatebyuser` | 用户修改自己的用户名/密码 |
| 用户 | GET | `/api/users` | 分页查询用户 |
| 用户 | POST | `/api/users` | 创建用户 |
| 用户 | PUT | `/api/users/{id}` | 更新用户 |
| 用户 | DELETE | `/api/users/{id}` | 删除用户 |
| 分类 | GET | `/api/taxonomy` | 获取分类树 DTO |
| 分类 | GET | `/api/taxonomy/tree` | 获取前端分类树 |
| 分类 | POST | `/api/taxonomy` | 新增分类 |
| 分类 | PUT | `/api/taxonomy/{id}` | 更新分类 |
| 分类 | DELETE | `/api/taxonomy/{id}` | 删除分类 |
| 知识库 | GET | `/api/knowledge/tree` | 获取知识库分类树 |
| 知识库 | GET | `/api/knowledge/detail/{speciesId}` | 获取害虫详情 |
| 知识库 | GET | `/api/knowledge/search` | 按名称查物种 ID |
| 搜索 | GET | `/api/search` | 害虫模糊搜索 |
| 识别 | POST | `/api/identify` | 上传图片并执行识别 |
| 预处理 | POST | `/api/preprocess/image` | 图像预处理 |
| 文件 | POST | `/api/files/upload` | 测试上传文件 |
| FastAPI | GET | `/health` | 算法服务健康检查 |
| FastAPI | POST | `/predict` | 算法检测 |
| FastAPI | POST | `/preprocess` | 算法预处理 |

## 6. Spring Boot 接口明细

### 6.1 首页模块

#### 6.1.1 获取首页欢迎语

- 方法：`GET`
- 路径：`/`
- 权限：匿名可访问
- 请求参数：无
- 返回类型：`text/plain`

示例响应：

```text
欢迎访问害虫检测平台
```

#### 6.1.2 获取系统状态

- 方法：`GET`
- 路径：`/status`
- 权限：匿名可访问
- 请求参数：无
- 返回类型：`text/plain`

示例响应：

```text
系统运行正常
```

### 6.2 认证模块

#### 6.2.1 用户登录

- 方法：`POST`
- 路径：`/api/auth/login`
- 权限：匿名可访问
- 请求体：JSON
- 响应格式：格式 A

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `username` | string | 是 | 用户名 |
| `password` | string | 是 | 密码 |

示例请求：

```json
{
  "username": "admin",
  "password": "123456"
}
```

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {
    "id": 1,
    "username": "admin",
    "password": "$2a$10$xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "role": "ADMIN",
    "createdAt": "2026-04-14T10:00:00Z",
    "avatarUrl": "/images/admin.jpg",
    "updatedAt": "2026-04-14T10:00:00Z"
  }
}
```

说明：

- 当前实现会直接返回 `User` 实体，因此响应中可能包含加密后的 `password` 字段。

#### 6.2.2 用户注册

- 方法：`POST`
- 路径：`/api/auth/register`
- 权限：匿名可访问
- 请求体：JSON
- 响应格式：格式 A

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `username` | string | 是 | 4 到 20 个字符 |
| `password` | string | 是 | 至少 6 位 |
| `confirmPassword` | string | 是 | 确认密码 |

示例请求：

```json
{
  "username": "user001",
  "password": "123456",
  "confirmPassword": "123456"
}
```

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": null
}
```

#### 6.2.3 上传头像

- 方法：`POST`
- 路径：`/api/auth/uploadavatar`
- 权限：匿名可访问
- 请求体：`multipart/form-data`
- 响应格式：格式 A

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `image` | file | 是 | 头像文件 |
| `userName` | string | 是 | 用户名 |

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": null
}
```

说明：

- 文件保存目录来自配置：`my.images.realpath`
- 用户头像字段 `avatarUrl` 当前保存的是文件名，例如 `2f1e...png`
- 静态访问前缀为 `/images/**`
- 因此前端通常需要自行拼接：`http://localhost:8081/images/{avatarUrl}`

#### 6.2.4 用户自行修改信息

- 方法：`POST`
- 路径：`/api/auth/updatebyuser`
- 代码设计权限：已认证用户
- 当前实现备注：认证链路未完整实现，联调时需重点确认
- 请求方式：`application/x-www-form-urlencoded` 或 URL Query 方式的 `@RequestParam`
- 响应格式：格式 A

请求参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `userId` | long | 是 | 用户 ID |
| `username` | string | 是 | 新用户名 |
| `password` | string | 是 | 新密码 |

示例请求：

```text
POST /api/auth/updatebyuser?userId=1&username=user002&password=654321
```

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {
    "id": 1,
    "username": "user002",
    "password": "$2a$10$xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
    "role": "USER",
    "createdAt": "2026-04-14T10:00:00Z",
    "avatarUrl": "8d0c9a4c-xxxx-xxxx-xxxx-xxxxxxxxxxxx.png",
    "updatedAt": "2026-04-14T10:00:00Z"
  }
}
```

### 6.3 用户管理模块

#### 6.3.1 分页查询用户

- 方法：`GET`
- 路径：`/api/users`
- 代码设计权限：管理员
- 当前实现备注：接口在 `SecurityConfig` 中被放行，且方法级权限可能未生效
- 响应格式：Spring Data `Page<User>`

请求参数：

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `page` | int | 否 | `0` | 页码，从 0 开始 |
| `size` | int | 否 | `10` | 每页数量 |
| `name` | string | 否 | 无 | 按用户名模糊搜索 |

示例请求：

```text
GET /api/users?page=0&size=10&name=admin
```

示例响应：

```json
{
  "content": [
    {
      "id": 1,
      "username": "admin",
      "password": "$2a$10$xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
      "role": "ADMIN",
      "createdAt": "2026-04-14T10:00:00Z",
      "avatarUrl": "/images/admin.jpg",
      "updatedAt": "2026-04-14T10:00:00Z"
    }
  ],
  "pageable": {},
  "last": true,
  "totalPages": 1,
  "totalElements": 1,
  "size": 10,
  "number": 0,
  "sort": {},
  "first": true,
  "numberOfElements": 1,
  "empty": false
}
```

#### 6.3.2 创建用户

- 方法：`POST`
- 路径：`/api/users`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 请求体：JSON
- 响应格式：直接返回 `User`

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `username` | string | 是 | 用户名，需唯一 |
| `password` | string | 否 | 不为空时会被加密存储 |
| `role` | string | 否 | 例如 `USER`、`ADMIN` |
| `avatarUrl` | string | 否 | 为空时默认 `/images/default-avatar.png` |

示例请求：

```json
{
  "username": "editor",
  "password": "123456",
  "role": "USER",
  "avatarUrl": "/images/default-avatar.png"
}
```

#### 6.3.3 更新用户

- 方法：`PUT`
- 路径：`/api/users/{id}`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 请求体：JSON
- 响应格式：直接返回 `User`

路径参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `id` | long | 是 | 用户 ID |

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `username` | string | 是 | 新用户名 |
| `password` | string | 否 | 传空则不更新密码 |
| `role` | string | 否 | 用户角色 |

示例请求：

```json
{
  "username": "editor2",
  "password": "654321",
  "role": "ADMIN"
}
```

#### 6.3.4 删除用户

- 方法：`DELETE`
- 路径：`/api/users/{id}`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 响应格式：空响应，HTTP 200

### 6.4 分类模块

#### 6.4.1 获取分类树 DTO

- 方法：`GET`
- 路径：`/api/taxonomy`
- 权限：匿名可访问
- 响应格式：`List<TaxonomyNodeDTO>`

示例响应：

```json
[
  {
    "id": 1,
    "name": "鳞翅目",
    "level": "order",
    "children": [
      {
        "id": 2,
        "name": "螟蛾科",
        "level": "family",
        "children": []
      }
    ]
  }
]
```

#### 6.4.2 获取前端格式分类树

- 方法：`GET`
- 路径：`/api/taxonomy/tree`
- 权限：匿名可访问
- 响应格式：`List<Map<String, Object>>`

字段说明：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | long | 节点 ID |
| `label` | string | 节点名称 |
| `level` | string | 层级 |
| `depth` | int | 深度 |
| `children` | array | 子节点 |

示例响应：

```json
[
  {
    "id": 1,
    "label": "鳞翅目",
    "level": "order",
    "depth": 1,
    "children": [
      {
        "id": 2,
        "label": "螟蛾科",
        "level": "family",
        "depth": 2,
        "children": []
      }
    ]
  }
]
```

#### 6.4.3 新增分类

- 方法：`POST`
- 路径：`/api/taxonomy`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 请求体：JSON
- 响应格式：直接返回 `Taxonomy`

请求体示例：

```json
{
  "name": "稻纵卷叶螟",
  "level": "species",
  "depth": 4,
  "parent": {
    "id": 3
  }
}
```

说明：

- 新增时可通过 `parent.id` 指定父节点

#### 6.4.4 更新分类

- 方法：`PUT`
- 路径：`/api/taxonomy/{id}`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 请求体：JSON
- 响应格式：直接返回 `Taxonomy`

说明：

- 当前实现会更新 `name`、`depth`、`level`、`children`
- 当前实现没有显式更新 `parent`

#### 6.4.5 删除分类

- 方法：`DELETE`
- 路径：`/api/taxonomy/{id}`
- 代码设计权限：管理员
- 当前实现备注：可能未严格鉴权
- 响应格式：空响应，HTTP 200

### 6.5 知识库模块

#### 6.5.1 获取知识库分类树

- 方法：`GET`
- 路径：`/api/knowledge/tree`
- 权限：匿名可访问
- 响应格式：格式 B

返回数据字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | long | 节点 ID |
| `name` | string | 节点名称 |
| `level` | string | 层级 |
| `children` | array | 子节点 |

示例响应：

```json
{
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "id": 1,
      "name": "鳞翅目",
      "level": "order",
      "children": []
    }
  ]
}
```

说明：

- 与 `/api/taxonomy/tree` 不同，这个接口使用字段 `name`
- `/api/taxonomy/tree` 使用字段 `label`

#### 6.5.2 获取害虫详情

- 方法：`GET`
- 路径：`/api/knowledge/detail/{speciesId}`
- 权限：匿名可访问
- 响应格式：格式 B

路径参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `speciesId` | long | 是 | 物种分类 ID |

示例响应：

```json
{
  "code": 200,
  "message": "操作成功",
  "data": {
    "name": "稻纵卷叶螟",
    "scientificName": "Cnaphalocrocis medinalis",
    "order": "鳞翅目",
    "family": "螟蛾科",
    "genus": "卷叶螟属",
    "species": "稻纵卷叶螟",
    "image": "http://localhost:8081/images/daozongjuanyeming.jpg",
    "morphology": "成虫前翅黄褐色，幼虫吐丝卷叶取食。",
    "harms": [
      "危害水稻叶片"
    ],
    "measures": [
      "农业防治",
      "药剂防治"
    ]
  }
}
```

#### 6.5.3 根据名称搜索物种 ID

- 方法：`GET`
- 路径：`/api/knowledge/search`
- 权限：匿名可访问
- 响应格式：格式 B

请求参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `keyword` | string | 是 | 害虫名称关键字 |

示例请求：

```text
GET /api/knowledge/search?keyword=稻纵卷叶螟
```

成功响应：

```json
{
  "code": 200,
  "message": "操作成功",
  "data": [12, 18]
}
```

未命中时：

- 控制器会抛出 `ResourceNotFoundException`
- 全局异常处理返回的是格式 A，而不是格式 B

示例错误响应：

```json
{
  "success": false,
  "code": 404,
  "message": "未找到匹配的害虫",
  "data": null
}
```

### 6.6 搜索模块

#### 6.6.1 害虫模糊搜索

- 方法：`GET`
- 路径：`/api/search`
- 权限：匿名可访问
- 响应格式：格式 A

请求参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `keyword` | string | 是 | 中文名或学名关键字 |

示例请求：

```text
GET /api/search?keyword=稻
```

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": [
    {
      "name": "稻纵卷叶螟",
      "scientificName": "Cnaphalocrocis medinalis",
      "order": "鳞翅目",
      "family": "螟蛾科",
      "genus": "稻纵卷叶螟",
      "species": "稻纵卷叶螟",
      "image": "/images/daozongjuanyeming.jpg",
      "morphology": "幼虫吐丝卷叶取食。",
      "harms": [
        "危害水稻叶片"
      ],
      "measures": [
        "农业防治",
        "药剂防治"
      ]
    }
  ]
}
```

说明：

- 当前代码中 `PestDetailDTO` 的 `genus`、`species` 赋值逻辑存在复用同一层级的情况
- 文档这里按当前返回字段名说明，不额外推断修正

### 6.7 害虫识别模块

#### 6.7.1 上传图片并识别

- 方法：`POST`
- 路径：`/api/identify`
- 权限：匿名可访问
- 请求体：`multipart/form-data`
- 响应格式：格式 A

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | 待识别图片 |
| `algorithm` | string | 是 | 算法名称，空时服务层默认写入 `My-EffNetV2` |

处理流程：

- 图片先保存到 `app.upload-dir`
- 然后按 `app.inference.mode` 调用：
- `fastapi`：调用 FastAPI `/predict`
- `process`：调用本地 Python 脚本 `algorithm/api_predict.py`
- 识别结果保存到 `detection_result` 表

示例响应：

```json
{
  "success": true,
  "code": 200,
  "message": "操作成功",
  "data": {
    "id": 15,
    "userId": 1,
    "imagePath": "a1b2c3d4-xxxx-xxxx-xxxx-xxxxxxxxxxxx_test.jpg",
    "algorithm": "My-EffNetV2",
    "detectionTime": "2026-04-14T15:20:30",
    "rawResult": "[{\"category\":\"稻纵卷叶螟\",\"confidence\":0.97,\"bbox\":[12,25,220,310]}]"
  }
}
```

说明：

- `rawResult` 当前是字符串类型
- 字符串内部实际是一段 JSON 数组
- 单个检测结果对象结构如下：

```json
{
  "category": "稻纵卷叶螟",
  "confidence": 0.97,
  "bbox": [12, 25, 220, 310]
}
```

### 6.8 图像预处理模块

#### 6.8.1 图像预处理

- 方法：`POST`
- 路径：`/api/preprocess/image`
- 权限：匿名可访问
- 请求体：`multipart/form-data`
- 返回类型：`text/plain`

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | 原始图像 |

响应说明：

- 成功时返回 Base64 Data URL 字符串
- 失败时返回以 `ERROR:` 开头的纯文本

成功响应示例：

```text
data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD...
```

失败响应示例：

```text
ERROR: Python script execution failed
```

说明：

- 当 `app.inference.mode=fastapi` 时，Spring Boot 会调用 FastAPI `/preprocess`
- 当 `app.inference.mode=process` 时，Spring Boot 会执行 `algorithm/image_pre.py`

### 6.9 文件模块

#### 6.9.1 测试文件上传

- 方法：`POST`
- 路径：`/api/files/upload`
- 权限：匿名可访问
- 请求体：`multipart/form-data`
- 返回类型：`text/plain`

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | 任意上传文件 |

成功响应示例：

```text
上传成功: test.jpg (大小: 12345 bytes)
```

失败响应示例：

```text
请选择文件上传
```

## 7. FastAPI 接口明细

说明：

- FastAPI 接口主要供 Spring Boot 内部调用
- 也可以在算法联调阶段单独测试

### 7.1 健康检查

- 方法：`GET`
- 路径：`/health`
- Base URL：`http://127.0.0.1:8000`
- 权限：无
- 响应格式：JSON

示例响应：

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_path": "E:\\project_code\\pests\\pests\\algorithm\\weights\\Epoch200-Total_Loss8.7340.pth",
  "model_exists": true,
  "model_error": null
}
```

### 7.2 图片检测

- 方法：`POST`
- 路径：`/predict`
- Base URL：`http://127.0.0.1:8000`
- 请求体：`multipart/form-data`
- 响应格式：JSON 数组

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | 待检测图片 |

示例响应：

```json
[
  {
    "category": "稻纵卷叶螟",
    "confidence": 0.9732,
    "bbox": [12, 25, 220, 310]
  }
]
```

错误响应示例：

```json
{
  "detail": "Model is not ready"
}
```

### 7.3 图片预处理

- 方法：`POST`
- 路径：`/preprocess`
- Base URL：`http://127.0.0.1:8000`
- 请求体：`multipart/form-data`
- 返回类型：`text/plain`

表单参数：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | 原始图片 |

成功响应示例：

```text
data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD...
```

错误响应示例：

```json
{
  "detail": "Unable to locate the four corners of the yellow board"
}
```

## 8. 数据模型说明

### 8.1 User

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | long | 主键 |
| `username` | string | 用户名 |
| `password` | string | 加密后的密码 |
| `role` | string | 角色，默认 `USER` |
| `createdAt` | instant | 创建时间 |
| `avatarUrl` | string | 头像地址或头像文件名 |
| `updatedAt` | instant | 更新时间 |

### 8.2 DetectionResult

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | long | 主键 |
| `userId` | long | 用户 ID，当前识别写死为 `1L` |
| `imagePath` | string | 上传后的图片文件名 |
| `algorithm` | string | 算法名称 |
| `detectionTime` | datetime | 识别时间 |
| `rawResult` | string | 检测结果 JSON 字符串 |

### 8.3 PestDetailDTO

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 害虫中文名 |
| `scientificName` | string | 学名 |
| `order` | string | 目 |
| `family` | string | 科 |
| `genus` | string | 属 |
| `species` | string | 种 |
| `image` | string | 图片地址 |
| `morphology` | string | 形态特征 |
| `harms` | string[] | 危害列表 |
| `measures` | string[] | 防治措施列表 |

### 8.4 TaxonomyNodeDTO

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | long | 节点 ID |
| `name` | string | 节点名称 |
| `level` | string | 层级名称 |
| `children` | `TaxonomyNodeDTO[]` | 子节点 |

## 9. 联调建议

### 9.1 推荐联调顺序

1. 先启动 FastAPI 服务并访问 `http://127.0.0.1:8000/health`
2. 再启动 Spring Boot 服务并访问 `http://localhost:8081/status`
3. 先联调 `/api/preprocess/image`
4. 再联调 `/api/identify`
5. 最后联调知识库与管理类接口

### 9.2 当前项目中需要特别注意的点

1. 响应结构不统一，有 JSON 包装、纯实体、纯字符串三种返回风格
2. `KnowledgeController` 与其他控制器使用的 `ApiResponse` 不同
3. `rawResult` 是字符串，不是对象数组
4. 用户相关接口当前可能返回加密后的 `password`
5. 头像字段 `avatarUrl` 的存储格式并不完全统一，有的带 `/images/` 前缀，有的只有文件名
6. 鉴权逻辑与注解设计存在差异，正式上线前建议统一梳理

## 10. 主要代码位置

- Spring Boot 接口层：`src/main/java/com/example/pests/controller`
- 识别服务实现：`src/main/java/com/example/pests/service/impl/DetectionServiceImpl.java`
- FastAPI 服务：`algorithm/fastapi_service.py`
- 项目配置：`src/main/resources/application.yml`

