# VEO 任务接口文档

---

## 1. 创建任务

**接口名称**：创建 VEO 任务

**接口路径**：`POST http://172.16.101.32:9898/internal_api/daas/veo/task/create`

**Content-Type**：`application/json`

### 入参

| 字段 | 类型 | 必填 | 说明                                                                                                                                   |
|---|---|---:|--------------------------------------------------------------------------------------------------------------------------------------|
| `prompt` | string | 是 | 提示词，去首尾空格后长度 1~2000                                                                                                                  |
| `type` | int | 是 | 任务类型：`0`=图片，`1`=视频                                                                                                                   |
| `image` | list\<string\> | 否 | 图片列表，每个元素为 URL 或 Base64 字符串。支持：① 图片 URL（`http://` 或 `https://` 开头）② Base64 带前缀（`data:image/xxx;base64,xxxx`）③ 纯 Base64 字符串。单张解码后不超过 10MB |
| `image_type` | string | 否 | 图片类型：`"url"` 或 `"base64"`，决定 image 列表中所有图片的类型。不传时根据第一张图片自动推断                                                                         |
| `gen_type` | int | 否 | 生成视频类型：`0`=帧，`1`=素材                                                                                                                  |
| `model_type` | int | 否 | 生成视频模型：`0`=lite，`1`=fast                                                                                                             |
| `priority` | int | 否 | 优先级，正整数，越大越先执行。不传时使用服务端默认值                                                                                                           |
| `proportion` | int | 否 | 宽高比：`0`=9:16，`1`=16:9。不传时默认 `0`（9:16）                                                                                           |
| `video_time` | int | 否 | 视频时长，单位秒，可选值：`4`、`6`、`8`。不传时默认 `8`                                                                                                     |

### 出参

**成功（HTTP 200）**

```json
{
    "code": 200,
    "message": "success",
    "data": {
        "task_id": "550e8400-e29b-41d4-a716-446655440000"
    }
}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | `200` 表示成功 |
| `message` | string | 固定 `success` |
| `data.task_id` | string | 任务 ID，UUID 格式，后续用此 ID 查询状态 |

**失败（HTTP 400）**

```json
{
    "code": 10002,
    "message": "参数错误，type 必须为 0（图片）或 1（视频）",
    "data": null
}
```

| 错误码 | message | 说明 |
|---:|---|---|
| `10001` | 参数校验失败，缺少必填参数 | prompt 缺失、为空、长度不在 1~2000 |
| `10002` | 参数错误，type 必须为 0（图片）或 1（视频） | type 不为 0 或 1 |
| `10003` | 图片格式不支持（非 Base64 或 URL 格式） | image 元素格式不合法 |
| `10004` | 图片大小超出限制 | image 单张解码后超过 10MB |
| `10005` | 参数错误，gen_type 必须为 0（帧）或 1（素材） | gen_type 不为 0 或 1 |
| `10006` | 参数错误，model_type 必须为 0（lite）或 1（fast） | model_type 不为 0 或 1 |
| `10007` | 参数错误，image_type 必须为 url 或 base64 | image_type 不为 'url' 或 'base64' |
| `10008` | 参数错误，priority 必须为正整数 | priority 非正整数 |
| `10009` | 参数错误，proportion 必须为 0（9:16）或 1（16:9） | proportion 不为 0 或 1 |
| `10010` | 参数错误，video_time 必须为 4、6 或 8 | video_time 不在可选值范围内 |
| `20001` | 任务创建失败（数据库写入异常） | MongoDB 异常 |
| `20002` | 任务推送到队列失败（Redis 异常） | Redis 异常，会自动回滚 MongoDB 记录 |

---

## 2. 查询任务状态

**接口名称**：查询 VEO 任务状态

**接口路径**：`GET http://172.16.101.32:9898/internal_api/daas/veo/task/status`

### 入参

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `task_id` | string | 是 | 创建任务返回的任务 ID，UUID 格式 |

### 出参

**成功（HTTP 200）**

```json
{
    "code": 200,
    "message": "success",
    "data": {
        "task_id": "550e8400-e29b-41d4-a716-446655440000",
        "msg": "排队中",
        "task_status": "pending",
        "type": 1,
        "gen_type": 1,
        "model_type": 0,
        "cos_url": null,
        "cos_key": null,
        "mime": null,
        "file_md5": null,
        "filesize": null,
        "video_time": null,
        "created_at": "2026-05-07 21:30:11",
        "updated_at": null
    }
}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | int | `200` 表示成功 |
| `message` | string | 固定 `success` |
| `data.task_id` | string | 任务 ID |
| `data.msg` | string | 任务状态描述：`排队中` / `执行中` / `已完成` / `失败` |
| `data.task_status` | string | 任务状态枚举：`pending`（排队中）/ `processing`（执行中）/ `completed`（已完成）/ `failed`（失败） |
| `data.type` | int | 任务类型：`0`=图片，`1`=视频 |
| `data.gen_type` | int / null | 生成视频类型：`0`=帧，`1`=素材。创建时未传则为 null |
| `data.model_type` | int / null | 生成视频模型：`0`=lite，`1`=fast。创建时未传则为 null |
| `data.cos_url` | string / null | COS 存储地址，任务未完成时为 null |
| `data.cos_key` | string / null | COS 对象 key，任务未完成时为 null |
| `data.mime` | string / null | 文件 MIME 类型，任务未完成时为 null |
| `data.file_md5` | string / null | 文件 MD5，任务未完成时为 null |
| `data.filesize` | int / null | 文件大小，单位 KB，任务未完成时为 null |
| `data.video_time` | int / null | 视频时长，单位秒，任务未完成时为 null |
| `data.error_msg` | string / null | 错误信息，**仅当 `task_status` 为 `failed` 时返回**，其他状态不返回此字段 |
| `data.created_at` | string / null | 创建时间，格式 `YYYY-MM-DD HH:MM:SS` |
| `data.updated_at` | string / null | 更新时间，格式 `YYYY-MM-DD HH:MM:SS` |

**失败（HTTP 400）**

```json
{
    "code": 30001,
    "message": "任务 ID 不存在",
    "data": null
}
```

| 错误码 | message | 说明 |
|---:|---|---|
| `10001` | 参数校验失败，缺少必填参数 | task_id 缺失、为空、不符合 UUID 格式 |
| `30001` | 任务 ID 不存在 | 数据库中查不到该任务 |
| `30002` | 任务查询失败（数据库读取异常） | MongoDB 查询异常 |

---

## 3. 完整调用 Demo

> 依赖：`pip install requests`

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-

import base64
import mimetypes
import time

import requests

API_HOST = "http://172.16.101.32:9898/internal_api"
TIMEOUT = 15


def file_to_base64(file_path):
    """本地图片转 data:image/...;base64,... 格式"""
    with open(file_path, "rb") as f:
        raw = f.read()
    mime, _ = mimetypes.guess_type(file_path)
    if not mime:
        mime = "image/jpeg"
    b64 = base64.b64encode(raw).decode("utf-8")
    return f"data:{mime};base64,{b64}"


# ============================================================
#  创建任务
# ============================================================
def create_task(prompt, image=None, image_type=None,
                task_type=1, gen_type=None, model_type=None,
                priority=None, proportion=None, video_time=None):
    """
    参数:
        prompt:      提示词（必填）
        image:       图片列表（可选），如 ["base64_1", "base64_2"]
        image_type:  图片类型，'url' 或 'base64'（可选）
        task_type:   任务类型，0=图片, 1=视频（默认 1）
        gen_type:    生成视频类型，0=帧, 1=素材（可选）
        model_type:  生成视频模型，0=lite, 1=fast（可选）
        priority:    优先级，正整数（可选）
        proportion:  宽高比，0=9:16, 1=16:9（可选，默认 0 即 9:16）
        video_time:  视频时长，4/6/8 秒（可选，默认 8）
    """
    url = API_HOST.rstrip("/") + "/daas/veo/task/create"

    body = {"prompt": prompt, "type": task_type}
    if image is not None:
        body["image"] = image
    if image_type is not None:
        body["image_type"] = image_type
    if gen_type is not None:
        body["gen_type"] = gen_type
    if model_type is not None:
        body["model_type"] = model_type
    if priority is not None:
        body["priority"] = priority
    if proportion is not None:
        body["proportion"] = proportion
    if video_time is not None:
        body["video_time"] = video_time

    resp = requests.post(url, json=body, timeout=TIMEOUT)
    return resp.json()


# ============================================================
#  查询任务状态
# ============================================================
def query_status(task_id):
    """
    参数:
        task_id: 任务 ID（必填）
    """
    url = API_HOST.rstrip("/") + "/daas/veo/task/status"
    resp = requests.get(url, params={"task_id": task_id}, timeout=TIMEOUT)
    return resp.json()


# ============================================================
#  完整流程：创建 → 轮询 → 获取结果
# ============================================================
def main():
    image1 = file_to_base64(r"C:\path\to\image1.jpg")
    image2 = file_to_base64(r"C:\path\to\image2.png")

    result = create_task(
        prompt="基于第一张图片的人生成这个人在第二张图上跑步的视频",
        image=[image1, image2],
        image_type="base64",
        task_type=1,
        gen_type=1,
        model_type=0,
        priority=10,
        proportion=0,
        video_time=8,
    )

    if result.get("code") != 200:
        print("创建失败:", result)
        return

    task_id = result["data"]["task_id"]
    print(f"任务已创建，task_id = {task_id}")

    for i in range(1, 11):
        time.sleep(5)
        status = query_status(task_id)

        if status.get("code") != 200:
            print(f"查询失败: {status}")
            continue

        data = status["data"]
        task_status = data.get("task_status", "")

        if task_status == "completed":
            print(f"任务完成！COS 地址: {data.get('cos_url')}")
            print(f"COS Key: {data.get('cos_key')}")
            print(f"文件大小: {data.get('filesize')} KB")
            print(f"视频时长: {data.get('video_time')} 秒")
            break
        elif task_status == "failed":
            print(f"任务失败，错误信息: {data.get('error_msg')}")
            break
        else:
            print(f"第 {i} 次查询，当前状态: {data.get('msg')} ({task_status})")


if __name__ == "__main__":
    main()
```

---

## 4. 限流

两个接口均限制 **50 次/秒**，超出返回：

```json
{"err": 429, "msg": "请求过于频繁"}
```

HTTP 状态码：`429`

---

## 5. 注意事项

1. **创建任务使用 JSON body**：Content-Type 为 `application/json`。
2. **image 直接传列表**：`"image": ["url1", "url2"]` 或 `"image": ["base64_1", "base64_2"]`。
3. **宽高比默认 0（9:16）**：`proportion` 不传时默认为 `0`（9:16），传 `1` 表示 16:9。
4. **任务初始状态为排队中**：创建成功后 `msg` 为 `排队中`，`task_status` 为 `pending`。
5. **error_msg 仅失败时返回**：查询状态接口中，`error_msg` 字段仅在 `task_status` 为 `failed` 时才会出现在返回结果中。
