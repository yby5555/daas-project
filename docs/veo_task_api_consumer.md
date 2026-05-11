# VEO 任务接口文档

> 适用对象：对接 `/internal_api/daas/veo/task` 的调用方

## 1. 接口概览

VEO 任务接口采用“提交任务 + 查询状态”的异步模式：

1. 调用 `create` 创建任务，获得 `task_id`
2. 调用 `status` 轮询任务状态，直到任务完成或失败

## 2. 基础信息

- 服务前缀：`/internal_api/daas/veo/task`
- 返回格式：`application/json`
- 鉴权方式：签名鉴权（`Sign-Value` 请求头）
- 限流：`50 requests / second / endpoint`

## 3. 鉴权说明

### 3.1 请求头

所有接口都需要传：

| Header | 是否必填 | 说明 |
| --- | --- | --- |
| `Sign-Value` | 是 | 请求签名值，使用 MD5 计算 |

### 3.2 签名参与参数

- `POST`：使用表单参数 `request.form`
- `GET`：使用 query 参数 `request.args`
- 参数中必须包含：`sign_timestamp`

### 3.3 签名算法

1. 将参与签名的参数按 **key 升序排序**
2. 拼接为 `key=value&key=value...`
3. 在末尾追加：`&key=<salt>`
4. 对最终字符串做 `MD5`，得到 32 位小写十六进制字符串

签名伪代码：

```python
from hashlib import md5


def signature(params: dict, salt: str) -> str:
    message = '&'.join([
        '='.join([str(v) for v in item])
        for item in sorted(params.items())
    ])
    message = f'{message}&key={salt}'
    return md5(message.encode('utf-8')).hexdigest()
```

### 3.4 时间戳要求

| 参数 | 位置 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `sign_timestamp` | query / form | 是 | UTC 毫秒时间戳，且必须在服务端当前时间的 **80 秒内** |

### 3.5 鉴权失败返回

HTTP 状态码：`400`

```json
{
  "err": 11,
  "msg": "参数错误"
}
```

---

## 4. 创建任务

### 4.1 接口信息

- **Method**: `POST`
- **Path**: `/internal_api/daas/veo/task/create`
- **Content-Type**: 推荐 `application/x-www-form-urlencoded`

### 4.2 请求参数

| 参数 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 任务提示词，长度 1~2000 字符 |
| `type` | int | 是 | 任务类型：`0`=图片，`1`=视频 |
| `image` | string | 否 | 参考图片；可传图片 URL，或 Base64 字符串（支持 `data:image/...;base64,...` 前缀） |
| `sign_timestamp` | string / int | 是 | UTC 毫秒时间戳，参与签名 |

### 4.3 参数说明

- `prompt` 不能为空
- `type` 仅支持 `0` 或 `1`
- `image` 可不传
- 如果传 `image`：
  - 支持 `http://` / `https://` URL
  - 支持 Base64 文本
  - Base64 解码后大小不能超过 **10 MB**
- `image` 不支持直接上传二进制文件对象；如需传图，请传 **URL** 或 **Base64 字符串**

### 4.4 请求示例

```bash
curl --location --request POST 'http://<host>/internal_api/daas/veo/task/create' \
  --header 'Sign-Value: <md5-signature>' \
  --header 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'prompt=生成一段城市夜景视频' \
  --data-urlencode 'type=1' \
  --data-urlencode 'image=https://example.com/reference.png' \
  --data-urlencode 'sign_timestamp=1745827200000'
```

### 4.5 成功返回

HTTP 状态码：`200`

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "8b4dd2d1-a4a8-4ec7-9290-d8fd3d55f9f1"
  }
}
```

### 4.6 失败返回

HTTP 状态码：`400`

```json
{
  "code": 10002,
  "message": "参数错误，type 必须为 0（图片）或 1（视频）",
  "data": null
}
```

### 4.7 业务错误码

| code | 含义 |
| --- | --- |
| `10001` | 参数校验失败，缺少必填参数 |
| `10002` | 参数错误，`type` 必须为 `0`（图片）或 `1`（视频） |
| `10003` | 图片格式不支持（非 Base64 或 URL 格式） |
| `10004` | 图片大小超出限制 |
| `20001` | 任务创建失败（数据库写入异常） |
| `20002` | 任务推送到队列失败（Redis 异常） |

---

## 5. 查询任务状态

### 5.1 接口信息

- **Method**: `GET`
- **Path**: `/internal_api/daas/veo/task/status`

### 5.2 请求参数

| 参数 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `task_id` | string | 是 | 创建任务返回的任务 ID，必须是 UUID 格式 |
| `sign_timestamp` | string / int | 是 | UTC 毫秒时间戳，参与签名 |

### 5.3 请求示例

```bash
curl --location --request GET 'http://<host>/internal_api/daas/veo/task/status?task_id=8b4dd2d1-a4a8-4ec7-9290-d8fd3d55f9f1&sign_timestamp=1745827200000' \
  --header 'Sign-Value: <md5-signature>'
```

### 5.4 成功返回

HTTP 状态码：`200`

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "8b4dd2d1-a4a8-4ec7-9290-d8fd3d55f9f1",
    "msg": "已完成",
    "type": 1,
    "video_url": "https://example.com/output.mp4",
    "cos_url": "https://example.com/output.mp4",
    "created_at": "2026-04-28 12:00:00",
    "updated_at": "2026-04-28 12:03:12",
    "error_msg": null
  }
}
```

### 5.5 返回字段说明

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `task_id` | string | 任务 ID |
| `msg` | string | 任务状态：`执行中` / `已完成` / `失败` |
| `type` | int | 任务类型：`0`=图片，`1`=视频 |
| `video_url` | string / null | 生成结果视频地址；未完成时通常为 `null` |
| `cos_url` | string / null | 存储地址；未完成时通常为 `null` |
| `created_at` | string / null | 创建时间，格式：`YYYY-MM-DD HH:mm:ss` |
| `updated_at` | string / null | 更新时间，格式：`YYYY-MM-DD HH:mm:ss` |
| `error_msg` | string / null | 失败原因；成功或未失败时通常为 `null` |

### 5.6 失败返回

HTTP 状态码：`400`

```json
{
  "code": 30001,
  "message": "任务 ID 不存在",
  "data": null
}
```

### 5.7 业务错误码

| code | 含义 |
| --- | --- |
| `10001` | 参数校验失败，缺少必填参数 / `task_id` 非法 |
| `30001` | 任务 ID 不存在 |
| `30002` | 任务查询失败（数据库读取异常） |

---

## 6. 通用返回结构

### 6.1 业务成功

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

### 6.2 业务失败

```json
{
  "code": 10001,
  "message": "参数校验失败，缺少必填参数",
  "data": null
}
```

### 6.3 网关 / 通用错误

| HTTP 状态码 | 返回示例 | 说明 |
| --- | --- | --- |
| `400` | `{"err":11,"msg":"参数错误"}` | 签名错误 / 签名过期 |
| `405` | `{"err":405,"msg":"请求方法错误"}` | 请求方法不正确 |
| `429` | `{"err":429,"msg":"请求过于频繁"}` | 触发限流 |
| `500` | `{"err":500,"msg":"服务器错误"}` | 服务端异常 |

---

## 7. 调用建议

1. 先调用 `create` 获取 `task_id`
2. 使用 `task_id` 调用 `status` 查询结果
3. 当 `msg` 为：
   - `执行中`：继续轮询
   - `已完成`：读取 `video_url` / `cos_url`
   - `失败`：读取 `error_msg`
4. 由于接口有限流，调用方应避免高频无间隔轮询

---

## 8. 对接注意事项

1. `sign_timestamp` 必须参与签名，且必须是 **UTC 毫秒时间戳**
2. `Sign-Value` 的计算参数必须与实际请求参数完全一致
3. 对于 `POST /create`，如果传了 `image`，签名时也必须包含 `image`
4. 所有业务失败响应都应优先读取 JSON 中的 `code` / `message`
5. 所有签名失败响应都应优先读取 JSON 中的 `err` / `msg`
