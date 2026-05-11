# -*- coding: utf-8 -*-
"""
    task.py
    ~~~~~~~

    veo 任务接口（API 层）

    路由:
        POST /daas/veo/task/create   创建任务（JSON body）
        GET  /daas/veo/task/status   查询任务状态（query string）
"""
from http import HTTPStatus

from flask import Blueprint, request

from apps.extensions.flask import jsonify
from apps.logic.api_limit import limiter
from apps.logic.veo.task import logic_task_create, logic_task_status

api = Blueprint('task', __name__, url_prefix='/task')


@api.route('/create', methods=['POST'])
@limiter.limit("50 per second")
def task_create():
    """
    创建 VEO 任务

    入参 (JSON body):
        prompt:         (必填) 提示词
        type:           (必填) 任务类型，0=图片, 1=视频
        image:          (可选) 图片列表，每个元素为 URL 或 Base64 字符串
        image_type:     (可选) 图片类型，'url' 或 'base64'，决定 image 列表中图片的类型
        gen_type:       (可选) 生成视频类型，0=帧, 1=素材
        model_type:     (可选) 生成视频模型，0=lite, 1=fast
        priority:       (可选) 优先级，数值越大越先执行，不传使用默认值
        proportion:     (可选) 宽高比，0=9:16, 1=16:9，不传默认 0
        video_time:     (可选) 视频时长，单位秒，可选值 4/6/8，默认 8

    出参:
        成功: {"code": 200, "message": "success", "data": {"task_id": "uuid"}}
        失败: {"code": xxxxx, "message": "错误描述", "data": null}
    """
    form_data = request.get_json(silent=True) or {}

    code, error, result, req_info = logic_task_create(form_data)
    if code != 1:
        return jsonify(code=error['code'], message=error['message'], data=None), HTTPStatus.BAD_REQUEST
    return jsonify(code=200, message='success', data=result), HTTPStatus.OK


@api.route('/status', methods=['GET'])
@limiter.limit("50 per second")
def task_status():
    """
    查询 VEO 任务状态

    入参 (query string):
        task_id: (必填) 任务 ID，UUID 格式

    出参:
        成功: {"code": 200, "message": "success", "data": {任务详情}}
        失败: {"code": xxxxx, "message": "错误描述", "data": null}
    """
    task_id = request.args.get('task_id')
    code, error, result, req_info = logic_task_status(task_id)
    if code != 1:
        return jsonify(code=error['code'], message=error['message'], data=None), HTTPStatus.BAD_REQUEST
    return jsonify(code=200, message='success', data=result), HTTPStatus.OK
