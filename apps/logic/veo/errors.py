# -*- coding: utf-8 -*-
"""
    errors.py
    ~~~~~~~~~

    veo 任务接口错误码定义

    错误码段:
        10xxx: 参数校验类错误
        20xxx: 任务创建类错误
        30xxx: 任务查询类错误
        50xxx: 服务端未知错误
"""


class Error:
    PARAMS_REQUIRED_ERROR = {
        'code': 10001,
        'message': '参数校验失败，缺少必填参数',
    }
    PARAMS_TYPE_ERROR = {
        'code': 10002,
        'message': '参数错误，type 必须为 0（图片）或 1（视频）',
    }
    IMAGE_FORMAT_ERROR = {
        'code': 10003,
        'message': '图片格式不支持（非 Base64 或 URL 格式）',
    }
    IMAGE_SIZE_ERROR = {
        'code': 10004,
        'message': '图片大小超出限制',
    }
    PARAMS_GEN_TYPE_ERROR = {
        'code': 10005,
        'message': '参数错误，gen_type 必须为 0（帧）或 1（素材）',
    }
    PARAMS_MODEL_TYPE_ERROR = {
        'code': 10006,
        'message': '参数错误，model_type 必须为 0（lite）或 1（fast）',
    }
    IMAGE_TYPE_ERROR = {
        'code': 10007,
        'message': '参数错误，image_type 必须为 url 或 base64',
    }
    PRIORITY_ERROR = {
        'code': 10008,
        'message': '参数错误，priority 必须为正整数',
    }
    PROPORTION_ERROR = {
        'code': 10009,
        'message': '参数错误，proportion 必须为 0（9:16）或 1（16:9）',
    }
    VIDEO_TIME_ERROR = {
        'code': 10010,
        'message': '参数错误，video_time 必须为 4、6 或 8',
    }
    TASK_CREATE_FAIL = {
        'code': 20001,
        'message': '任务创建失败（数据库写入异常）',
    }
    TASK_QUEUE_FAIL = {
        'code': 20002,
        'message': '任务推送到队列失败（Redis 异常）',
    }
    TASK_ID_NOT_FOUND = {
        'code': 30001,
        'message': '任务 ID 不存在',
    }
    TASK_QUERY_FAIL = {
        'code': 30002,
        'message': '任务查询失败（数据库读取异常）',
    }
    UNKNOWN_ERROR = {
        'code': 50000,
        'message': '服务端未知错误',
    }
