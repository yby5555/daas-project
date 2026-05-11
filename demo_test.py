#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
双击即可运行的 veo task 测试 demo。

行为：
1. 直接调用 create 接口
2. 如果拿到 task_id，则自动调用 status 接口
3. 默认轮询几次，方便直接看效果

说明：
- 不依赖当前项目任何模块
- 只使用 Python 标准库
- 签名已内置自动处理，无需手动输入
"""

import base64
import hashlib
import json
import mimetypes
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


# =========================
# 可直接改这里
# =========================
API_ROOT = "http://127.0.0.1:9898/internal_api"
SALT = "salt"
PROMPT = "生成一个电影感的短视频，城市夜景，镜头缓慢推进"
TASK_TYPE = 1  # 0=图片, 1=视频

# 三选一即可，不需要就都保持 None
IMAGE_URL = None
IMAGE_BASE64 = None
IMAGE_FILE = None

TIMEOUT_SECONDS = 15
SKIP_SSL_VERIFY = False

# 是否自动查询状态
AUTO_QUERY_STATUS = True

# 轮询设置
POLL_INTERVAL_SECONDS = 5
POLL_MAX_TIMES = 3
# =========================


CREATE_PATH = "/daas/veo/task/create"
STATUS_PATH = "/daas/veo/task/status"


def build_sign(params, salt):
    message = "&".join(f"{k}={v}" for k, v in sorted(params.items()))
    message = f"{message}&key={salt}"
    return hashlib.md5(message.encode("utf-8")).hexdigest()


def build_timestamp_ms():
    return str(int(time.time() * 1000))


def build_data_uri_from_file(file_path):
    with open(file_path, "rb") as f:
        raw = f.read()
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = "image/png"
    encoded = base64.b64encode(raw).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def resolve_image():
    if IMAGE_URL:
        return IMAGE_URL
    if IMAGE_BASE64:
        return IMAGE_BASE64
    if IMAGE_FILE:
        return build_data_uri_from_file(IMAGE_FILE)
    return None


def make_context(skip_ssl_verify):
    if skip_ssl_verify:
        return ssl._create_unverified_context()
    return None


def do_request(method, url, params=None, headers=None, timeout=15, skip_ssl_verify=False):
    params = params or {}
    headers = headers or {}
    context = make_context(skip_ssl_verify)

    if method.upper() == "GET":
        query = urllib.parse.urlencode(params)
        if query:
            url = f"{url}?{query}"
        req = urllib.request.Request(url, method="GET", headers=headers)
    else:
        body = urllib.parse.urlencode(params).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            method=method.upper(),
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
                **headers,
            },
        )

    try:
        with urllib.request.urlopen(req, timeout=timeout, context=context) as resp:
            status_code = resp.status
            text = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        status_code = e.code
        text = e.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as e:
        return 0, {"network_error": str(e)}
    except socket.timeout:
        return 0, {"network_error": "request timed out"}
    except Exception as e:
        return 0, {"network_error": str(e)}

    try:
        return status_code, json.loads(text)
    except json.JSONDecodeError:
        return status_code, {"raw_text": text}


def call_create():
    url = API_ROOT.rstrip("/") + CREATE_PATH
    params = {
        "prompt": PROMPT,
        "type": str(TASK_TYPE),
        "sign_timestamp": build_timestamp_ms(),
    }
    image = resolve_image()
    if image:
        params["image"] = image

    headers = {"Sign-Value": build_sign(params, SALT)}
    return do_request(
        "POST",
        url,
        params=params,
        headers=headers,
        timeout=TIMEOUT_SECONDS,
        skip_ssl_verify=SKIP_SSL_VERIFY,
    )


def call_status(task_id):
    url = API_ROOT.rstrip("/") + STATUS_PATH
    params = {
        "task_id": task_id,
        "sign_timestamp": build_timestamp_ms(),
    }
    headers = {"Sign-Value": build_sign(params, SALT)}
    return do_request(
        "GET",
        url,
        params=params,
        headers=headers,
        timeout=TIMEOUT_SECONDS,
        skip_ssl_verify=SKIP_SSL_VERIFY,
    )


def print_result(title, status_code, body):
    print(f"\n===== {title} =====")
    print(f"HTTP Status: {status_code}")
    print(json.dumps(body, ensure_ascii=False, indent=2))


def parse_task_id(body):
    if not isinstance(body, dict):
        return None
    data = body.get("data")
    if not isinstance(data, dict):
        return None
    return data.get("task_id")


def ensure_config():
    if TASK_TYPE not in (0, 1):
        raise ValueError("TASK_TYPE 只能是 0 或 1")
    if IMAGE_FILE and not os.path.exists(IMAGE_FILE):
        raise FileNotFoundError(f"图片文件不存在: {IMAGE_FILE}")


def main():
    print("=" * 60)
    print("veo task demo：直接运行版本")
    print("=" * 60)
    print(f"API_ROOT: {API_ROOT}")
    print(f"PROMPT: {PROMPT}")
    print(f"TASK_TYPE: {TASK_TYPE}")

    ensure_config()

    create_status, create_body = call_create()
    print_result("CREATE RESULT", create_status, create_body)

    task_id = parse_task_id(create_body)
    if not AUTO_QUERY_STATUS:
        return 0 if create_status else 1

    if not task_id:
        print("\n未获取到 task_id，跳过 status 请求。")
        return 1

    print(f"\n拿到 task_id: {task_id}")

    for i in range(1, POLL_MAX_TIMES + 1):
        print(f"\n--- 第 {i}/{POLL_MAX_TIMES} 次查询状态 ---")
        status_code, status_body = call_status(task_id)
        print_result("STATUS RESULT", status_code, status_body)

        if i < POLL_MAX_TIMES:
            time.sleep(POLL_INTERVAL_SECONDS)

    return 0


if __name__ == "__main__":
    exit_code = 1
    try:
        exit_code = main()
    except Exception as e:
        print("\n===== ERROR =====")
        print(str(e))
    finally:
        print("\n运行结束，按回车退出...")
        input()
    sys.exit(exit_code)
