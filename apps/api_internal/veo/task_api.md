# VEO 任务接口文档

基于以下代码整理：

- `apps/api_internal/veo/task.py`
- `apps/api_internal/veo/__init__.py`
- `apps/logic/veo/task.py`
- `apps/logic/veo/errors.py`
- `apps/logic/permission.py`
- `apps/extensions/response_handler.py`

---

## 1. 接口总览

接口基础前缀：

```text
/internal_api/daas/veo/task
```

接口列表：

1. 创建任务  
   `POST /internal_api/daas/veo/task/create`

2. 查询任务状态  
   `GET /internal_api/daas/veo/task/status`

---

## 2. 通用规则

### 2.1 鉴权

两个接口都使用 `@sign_auth` 鉴权。

#### 请求头

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `Sign-Value` | string | 是 | 请求签名 |

#### 公共参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `sign_timestamp` | string/int | 是 | 毫秒时间戳，且必须在 80 秒内有效 |

#### 签名说明

- `GET`：签名参数来自 `query string`
- `POST`：签名参数来自 `form 表单`
- 参数按 key 排序
- 拼接为 `key=value&key=value`
- 末尾追加 `&key=<server.salt>`
- 对最终字符串做 `MD5`
- 结果写入请求头 `Sign-Value`

伪代码：

```python
message = '&'.join(['='.join([str(k), str(v)]) for k, v in sorted(params.items())])
message = f'{message}&key={salt}'
sign = md5(message.encode("utf-8")).hexdigest()
```

---

### 2.2 限流

两个接口限流：

```text
50 per second
```

超限时返回：

```json
{
  "err": 429,
  "msg": "请求过于频繁"
}
```

---

### 2.3 成功返回格式

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

---

### 2.4 业务失败返回格式

业务校验失败时，HTTP 状态码为 `400`，返回格式：

```json
{
  "code": 10001,
  "message": "参数校验失败，缺少必填参数",
  "data": null
}
```

---

### 2.5 鉴权失败返回格式

签名失败时，不走业务层 `code/message/data` 结构，而是返回：

```json
{
  "err": 11,
  "msg": "参数错误"
}
```

HTTP 状态码：`400`

---

## 3. 创建任务

### 3.1 接口信息

- **URL**：`POST /internal_api/daas/veo/task/create`
- **Content-Type**：`application/x-www-form-urlencoded` 或 `multipart/form-data`
- **说明**：创建 VEO 任务并返回任务 ID

---

### 3.2 请求参数

#### Header

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `Sign-Value` | string | 是 | 请求签名 |

#### Form 参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `prompt` | string | 是 | 提示词，去首尾空格后不能为空，长度 1~2000 |
| `type` | int/string | 是 | 任务类型：`0=图片`，`1=视频` |
| `image` | string | 否 | 图片输入，支持 URL 或 Base64，最大 10MB |
| `sign_timestamp` | string/int | 是 | 毫秒时间戳，80 秒内有效 |

---

### 3.3 参数校验规则

#### `prompt`

- 必须是字符串
- `strip()` 后不能为空
- 长度范围：`1 ~ 2000`

#### `type`

仅允许以下值：

- `0`：图片任务
- `1`：视频任务

#### `image`

当前代码中为**非必填**。

支持两种格式：

1. 图片 URL  
   示例：`https://example.com/demo.jpg`

2. Base64  
   支持：
   - 带前缀：`data:image/png;base64,xxxx`
   - 纯 Base64 内容

限制：

- Base64 解码后图片大小不能超过 `10MB`

---

### 3.4 成功响应

#### HTTP 状态码

`200 OK`

#### 返回字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | 固定 `200` |
| `message` | string | 固定 `success` |
| `data.task_id` | string | 任务 ID，UUID 格式 |

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

---

### 3.5 失败响应

#### HTTP 状态码

`400 Bad Request`

#### 错误码

| code | message | 说明 |
|---:|---|---|
| `10001` | 参数校验失败，缺少必填参数 | `prompt` 缺失、为空、长度不合法等 |
| `10002` | 参数错误，type 必须为 0（图片）或 1（视频） | `type` 非法 |
| `10003` | 图片格式不支持（非 Base64 或 URL 格式） | `image` 非法 |
| `10004` | 图片大小超出限制 | `image` 解码后超过 10MB |
| `20001` | 任务创建失败（数据库写入异常） | Mongo 插入失败 |
| `20002` | 任务推送到队列失败（Redis 异常） | Redis 入队失败 |

#### 响应示例

```json
{
  "code": 10002,
  "message": "参数错误，type 必须为 0（图片）或 1（视频）",
  "data": null
}
```

---

## 4. 查询任务状态

### 4.1 接口信息

- **URL**：`GET /internal_api/daas/veo/task/status`
- **说明**：根据任务 ID 查询任务状态

---

### 4.2 请求参数

#### Header

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `Sign-Value` | string | 是 | 请求签名 |

#### Query 参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `task_id` | string | 是 | 任务 ID，必须为 UUID 格式 |
| `sign_timestamp` | string/int | 是 | 毫秒时间戳，80 秒内有效 |

---

### 4.3 参数校验规则

#### `task_id`

- 必须是字符串
- `strip()` 后不能为空
- 必须匹配 UUID 格式

格式示例：

```text
550e8400-e29b-41d4-a716-446655440000
```

对应正则：

```regex
^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$
```

---

### 4.4 成功响应

#### HTTP 状态码

`200 OK`

#### 返回字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | 固定 `200` |
| `message` | string | 固定 `success` |
| `data.task_id` | string | 任务 ID |
| `data.msg` | string | 任务状态 |
| `data.type` | int | 任务类型：`0=图片`，`1=视频` |
| `data.video_url` | string/null | 生成视频地址 |
| `data.cos_url` | string/null | COS 存储地址 |
| `data.created_at` | string/null | 创建时间，格式：`%Y-%m-%d %H:%M:%S` |
| `data.updated_at` | string/null | 更新时间，格式：`%Y-%m-%d %H:%M:%S` |
| `data.error_msg` | string/null | 错误信息 |

#### `msg` 可能值

从当前代码常量推断，典型状态包括：

- `执行中`
- `已完成`
- `失败`

#### 响应示例

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "550e8400-e29b-41d4-a716-446655440000",
    "msg": "执行中",
    "type": 1,
    "video_url": null,
    "cos_url": null,
    "created_at": "2026-05-07 21:30:11",
    "updated_at": null,
    "error_msg": null
  }
}
```

---

### 4.5 失败响应

#### HTTP 状态码

`400 Bad Request`

#### 错误码

| code | message | 说明 |
|---:|---|---|
| `10001` | 参数校验失败，缺少必填参数 | `task_id` 缺失、为空或格式不正确 |
| `30001` | 任务 ID 不存在 | 查询不到任务 |
| `30002` | 任务查询失败（数据库读取异常） | Mongo 查询异常 |

#### 响应示例

```json
{
  "code": 30001,
  "message": "任务 ID 不存在",
  "data": null
}
```

---

## 5. 请求示例

### 5.1 创建任务

```bash
curl -X POST "http://<host>/internal_api/daas/veo/task/create" \
  -H "Sign-Value: <md5签名>" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "prompt=生成一段城市夜景视频" \
  -d "type=1" \
  -d "image=https://example.com/demo.jpg" \
  -d "sign_timestamp=1778161481000"
```

### 5.2 查询任务状态

```bash
curl -X GET "http://<host>/internal_api/daas/veo/task/status?task_id=550e8400-e29b-41d4-a716-446655440000&sign_timestamp=1778161481000" \
  -H "Sign-Value: <md5签名>"
```

---

## 6. 注意事项

1. `create` 接口使用 `request.form` 取参，不支持直接传 JSON body。
2. `image` 当前代码里不是必填参数。
3. 成功返回结构为 `code/message/data`。
4. 鉴权失败、限流失败等框架级错误，返回结构为 `err/msg`。
5. `status` 接口中的时间格式固定为：

```text
YYYY-MM-DD HH:MM:SS
```

