#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
veo task 简易调用 demo

说明:
- 使用 requests 库发送 HTTP 请求
- JSON body 传参，image 直接传列表
- 无需签名
"""
import base64
import mimetypes
import os
import sys
import time

import requests


API_ROOT = "http://127.0.0.1:9898/internal_api"
IMAGE_FILE = r"C:\Users\a\Desktop\网易易盾1\mmexport1712838517672.jpg"
IMAGE_FILE_2 = r"E:\2026_SKILL\img.png"
TIMEOUT = 15


def file_to_base64(path):
    with open(path, "rb") as f:
        raw = f.read()
    mime, _ = mimetypes.guess_type(path)
    if not mime:
        mime = "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(raw).decode('utf-8')}"


def create_task(prompt, image=None, image_type=None, task_type=1,
                gen_type=None, model_type=None, priority=None):
    """
    创建任务

    参数:
        prompt:      提示词（必填）
        image:       图片列表（可选），如 ["base64_1", "base64_2"]
        image_type:  图片类型，'url' 或 'base64'（可选）
        task_type:   任务类型，0=图片, 1=视频（默认 1）
        gen_type:    生成视频类型，0=帧, 1=素材（可选）
        model_type:  生成视频模型，0=lite, 1=fast（可选）
        priority:    优先级，正整数（可选）
    """
    url = API_ROOT.rstrip("/") + "/daas/veo/task/create"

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

    resp = requests.post(url, json=body, timeout=TIMEOUT)
    result = resp.json()
    print(f"\n[CREATE] HTTP {resp.status_code}")
    print(_pretty(result))
    return result


def query_status(task_id):
    """
    查询任务状态

    参数:
        task_id: 任务 ID
    """
    url = API_ROOT.rstrip("/") + "/daas/veo/task/status"
    resp = requests.get(url, params={"task_id": task_id}, timeout=TIMEOUT)
    result = resp.json()
    print(f"\n[STATUS] HTTP {resp.status_code}")
    print(_pretty(result))
    return result


def _pretty(d):
    import json
    return json.dumps(d, ensure_ascii=False, indent=2)


def main():
    print("=" * 50)
    print("VEO Task Demo")
    print("=" * 50)

    if not os.path.exists(IMAGE_FILE):
        print(f"图片不存在: {IMAGE_FILE}")
        return
    if not os.path.exists(IMAGE_FILE_2):
        print(f"图片不存在: {IMAGE_FILE_2}")
        return

    image_b64 = file_to_base64(IMAGE_FILE)
    image_b64_2 = file_to_base64(IMAGE_FILE_2)

    result = create_task(
        prompt="基于第一张图片的人生成这个人在第二张图上跑步的视频",
        image=[image_b64, image_b64_2],
        image_type="base64",
        task_type=1,
        gen_type=1,
        model_type=0,
        priority=10,
    )

    if result.get("code") != 200:
        print("创建失败")
        return

    task_id = result["data"]["task_id"]
    print(f"\ntask_id: {task_id}")

    for i in range(1, 11):
        time.sleep(5)
        print(f"\n--- 第 {i}/10 次查询 ---")
        status = query_status(task_id)
        msg = status.get("data", {}).get("msg", "")
        if msg == "已完成":
            print("任务完成！")
            break
        elif msg == "失败":
            print("任务失败")
            break


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        input("\n按回车退出...")
