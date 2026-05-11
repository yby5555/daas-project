# -*- coding: utf-8 -*-
"""
    task.py
    ~~~~~~~

    veo 任务接口业务逻辑层

    主要功能:
        - 创建 VEO 任务（参数校验、写入数据库、推入 Redis 队列）
        - 查询任务状态

    调用链路:
        API 层 (apps/api_internal/veo/task.py)
            → 本模块 logic_task_create / logic_task_status
                → 数据模型 TaskRecord (MongoDB)
                → 任务队列 (Redis Sorted Set)

    入参来源:
        - 创建任务: API 层传入 form 表单数据 (dict)
        - 查询状态: API 层传入 task_id (str)

    统一返回格式:
        (code, error, result, req_info)
        code:     1=成功, 0=失败
        error:    成功时为 {}, 失败时为 Error 字典 {'code': xxx, 'message': xxx}
        result:   成功时为业务数据 dict, 失败时为 None
        req_info: 预留字段，当前为 None
"""
import json
import logging
import re
import uuid
from datetime import datetime

from apps.logic.veo.errors import Error
from apps.datasource.task_service_queue import (
    task_service_queue_client,
    task_service_queue_default_priority,
    task_service_queue_key,
)
from apps.model.veo.task_record import TaskRecord
from apps.utils.time_helper import datetime2string

logger = logging.getLogger('default')

# 任务类型常量
TASK_TYPE_IMAGE = 0
TASK_TYPE_VIDEO = 1

# 任务状态描述常量
TASK_MSG_QUEUING = '排队中'
TASK_MSG_RUNNING = '执行中'
TASK_MSG_SUCCESS = '已完成'
TASK_MSG_FAILED = '失败'

# 任务状态枚举常量
TASK_STATUS_PENDING = 'pending'
TASK_STATUS_PROCESSING = 'processing'
TASK_STATUS_COMPLETED = 'completed'
TASK_STATUS_FAILED = 'failed'

# 宽高比常量
PROPORTION_9_16 = 0
PROPORTION_16_9 = 1
VALID_PROPORTIONS = (PROPORTION_9_16, PROPORTION_16_9)
DEFAULT_PROPORTION = PROPORTION_9_16

# 视频时长常量
DEFAULT_VIDEO_TIME = 8
VALID_VIDEO_TIMES = (4, 6, 8)

# 生成视频类型常量
GEN_TYPE_FRAME = 0
GEN_TYPE_MATERIAL = 1

# 生成视频模型常量
MODEL_TYPE_LITE = 0
MODEL_TYPE_FAST = 1

# 图片类型常量
IMAGE_TYPE_URL = 'url'
IMAGE_TYPE_BASE64 = 'base64'
VALID_IMAGE_TYPES = (IMAGE_TYPE_URL, IMAGE_TYPE_BASE64)

# 参数限制
MAX_PROMPT_LENGTH = 2000
MAX_IMAGE_SIZE = 10 * 1024 * 1024

# 队列分数计算常量
QUEUE_SCORE_TIME_SCALE = 10 ** 13
QUEUE_SCORE_TIME_MAX = (10 ** 13) - 1

# 正则
BASE64_IMAGE_PATTERN = re.compile(r'^data:image/[^;]+;base64,', re.I)
UUID_PATTERN = re.compile(
    r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
)


def _validate_single_image(image_str):
    """
    校验单张图片的合法性

    入参:
        image_str: 图片字符串，支持 URL（http/https 开头）或 Base64 格式

    出参:
        (is_valid, result)
        is_valid: bool，校验是否通过
        result:   通过时为处理后的图片字符串，失败时为 Error 字典
    """
    if not isinstance(image_str, str):
        return False, Error.IMAGE_FORMAT_ERROR

    image_str = image_str.strip()
    if not image_str:
        return False, Error.IMAGE_FORMAT_ERROR

    if image_str.startswith('http://') or image_str.startswith('https://'):
        return True, image_str

    if BASE64_IMAGE_PATTERN.match(image_str):
        payload = image_str.split(',', 1)[1]
    else:
        payload = image_str

    try:
        import base64
        decoded = base64.b64decode(payload, validate=True)
    except Exception:
        return False, Error.IMAGE_FORMAT_ERROR

    if len(decoded) > MAX_IMAGE_SIZE:
        return False, Error.IMAGE_SIZE_ERROR

    return True, image_str


def _validate_image_list(image):
    """
    校验图片列表，image 必须为 list 类型

    入参:
        image: 图片数据，必须为 list，每个元素为 URL 或 Base64 字符串。
               None 或空列表表示不传图片。

    出参:
        (is_valid, result)
        is_valid: bool，校验是否通过
        result:   通过时为图片列表 []（空列表表示无图片），失败时为 Error 字典
    """
    if image is None:
        return True, []

    if not isinstance(image, list):
        return False, Error.IMAGE_FORMAT_ERROR

    if not image:
        return True, []

    validated = []
    for item in image:
        is_valid, result = _validate_single_image(item)
        if not is_valid:
            return False, result
        validated.append(result)
    return True, validated


def _validate_task_type(task_type):
    """
    校验任务类型

    入参:
        task_type: 任务类型值，需为 0（图片）或 1（视频）

    出参:
        (value, is_valid)
        value:    转为 int 后的任务类型，校验失败时为 None
        is_valid: bool
    """
    try:
        task_type = int(task_type)
        assert task_type in (TASK_TYPE_IMAGE, TASK_TYPE_VIDEO)
    except Exception:
        return None, False
    return task_type, True


def _validate_gen_type(gen_type):
    """
    校验生成视频类型

    入参:
        gen_type: 生成视频类型值，需为 0（帧）或 1（素材）

    出参:
        (value, is_valid)
        value:    转为 int 后的生成类型，校验失败时为 None
        is_valid: bool
    """
    try:
        gen_type = int(gen_type)
        assert gen_type in (GEN_TYPE_FRAME, GEN_TYPE_MATERIAL)
    except Exception:
        return None, False
    return gen_type, True


def _validate_model_type(model_type):
    """
    校验生成视频模型

    入参:
        model_type: 生成视频模型值，需为 0（lite）或 1（fast）

    出参:
        (value, is_valid)
        value:    转为 int 后的模型类型，校验失败时为 None
        is_valid: bool
    """
    try:
        model_type = int(model_type)
        assert model_type in (MODEL_TYPE_LITE, MODEL_TYPE_FAST)
    except Exception:
        return None, False
    return model_type, True


def _validate_image_type(image_type):
    """
    校验图片类型字符串

    入参:
        image_type: 图片类型，需为 'url' 或 'base64'

    出参:
        (value, is_valid)
        value:    校验后的图片类型字符串，校验失败时为 None
        is_valid: bool
    """
    if not isinstance(image_type, str):
        return None, False
    image_type = image_type.strip().lower()
    if image_type not in VALID_IMAGE_TYPES:
        return None, False
    return image_type, True


def _validate_priority(priority):
    """
    校验优先级

    入参:
        priority: 优先级数值，需为正整数

    出参:
        (value, is_valid)
        value:    转为 int 后的优先级，校验失败时为 None
        is_valid: bool
    """
    try:
        priority = int(priority)
        assert priority > 0
    except Exception:
        return None, False
    return priority, True


def _validate_proportion(proportion):
    """
    校验宽高比

    入参:
        proportion: 宽高比，0=9:16, 1=16:9
                    传入 None 时使用默认值 0（9:16）

    出参:
        (value, is_valid)
        value:    转为 int 后的宽高比，校验失败时为 None
        is_valid: bool
    """
    if proportion is None:
        return DEFAULT_PROPORTION, True
    try:
        proportion = int(proportion)
        assert proportion in VALID_PROPORTIONS
    except Exception:
        return None, False
    return proportion, True


def _validate_video_time(video_time):
    """
    校验视频时长

    入参:
        video_time: 视频时长，单位秒，可选值为 4、6、8
                    传入 None 时使用默认值 8

    出参:
        (value, is_valid)
        value:    校验后的视频时长 int，校验失败时为 None
        is_valid: bool
    """
    if video_time is None:
        return DEFAULT_VIDEO_TIME, True
    try:
        video_time = int(video_time)
        assert video_time in VALID_VIDEO_TIMES
    except Exception:
        return None, False
    return video_time, True


def _build_image_payload(image_list, image_type):
    """
    根据图片列表和图片类型构建存储 payload

    入参:
        image_list: 校验后的图片列表，空列表表示无图片
        image_type: 图片类型字符串，'url' 或 'base64'，决定 image_value 列表中所有图片的类型

    出参:
        dict，包含 image_value 和 image_type。
        空列表时返回空 dict。
    """
    if not image_list:
        return {}

    return {
        'image_value': image_list,
        'image_type': image_type,
    }


def _build_task_doc(task_id, prompt, task_type, gen_type, model_type, priority, proportion, video_time, image_list, image_type):
    """
    构建写入 MongoDB 的任务文档，None 值字段不写入

    入参:
        task_id:     任务 ID，UUID 格式
        prompt:      提示词
        task_type:   任务类型，0=图片, 1=视频
        gen_type:    生成视频类型，0=帧, 1=素材，可为 None
        model_type:  生成视频模型，0=lite, 1=fast，可为 None
        priority:    优先级，可为 None（使用默认值时不写入）
        proportion:  宽高比，0=9:16, 1=16:9
        video_time:  视频时长，单位秒，如 8
        image_list:  校验后的图片列表
        image_type:  图片类型字符串，可为 None

    出参:
        dict，MongoDB 文档，不包含值为 None 的字段
    """
    now = datetime.now()

    task_doc = {
        TaskRecord.Field._id: task_id,
        TaskRecord.Field.prompt: prompt,
        TaskRecord.Field.task_type: task_type,
        TaskRecord.Field.msg: TASK_MSG_QUEUING,
        TaskRecord.Field.task_status: TASK_STATUS_PENDING,
        TaskRecord.Field.proportion: proportion,
        TaskRecord.Field.video_time: video_time,
        TaskRecord.Field.created_at: now,
    }

    if gen_type is not None:
        task_doc[TaskRecord.Field.gen_type] = gen_type

    if model_type is not None:
        task_doc[TaskRecord.Field.model_type] = model_type

    if priority is not None:
        task_doc[TaskRecord.Field.priority] = priority

    task_doc.update(_build_image_payload(image_list, image_type))

    return task_doc


def _build_queue_payload(task_id, prompt, task_type, gen_type, model_type, priority, proportion, video_time, image_list, image_type):
    """
    构建推入 Redis 队列的消息体

    入参:
        task_id:     任务 ID
        prompt:      提示词
        task_type:   任务类型
        gen_type:    生成视频类型，可为 None
        model_type:  生成视频模型，可为 None
        priority:    优先级，可为 None
        proportion:  宽高比，0=9:16, 1=16:9
        video_time:  视频时长，单位秒，如 8
        image_list:  校验后的图片列表
        image_type:  图片类型字符串，可为 None

    出参:
        dict，队列消息体，不包含值为 None 的字段
    """
    queue_payload = {
        TaskRecord.Field._id: task_id,
        TaskRecord.Field.prompt: prompt,
        TaskRecord.Field.task_type: task_type,
        TaskRecord.Field.proportion: proportion,
        TaskRecord.Field.video_time: video_time,
    }

    if gen_type is not None:
        queue_payload[TaskRecord.Field.gen_type] = gen_type

    if model_type is not None:
        queue_payload[TaskRecord.Field.model_type] = model_type

    if priority is not None:
        queue_payload[TaskRecord.Field.priority] = priority

    queue_payload.update(_build_image_payload(image_list, image_type))

    return queue_payload


def _build_queue_score(priority, created_at):
    """
    计算 Redis 有序集合的分数，用于任务优先级排序

    入参:
        priority:   优先级数值
        created_at: 任务创建时间 (datetime)

    出参:
        float，队列分数。priority 越大 → 分数越大 → 越先执行（由消费者取值方式决定）。
        同优先级下，先创建的任务分数越高。
    """
    priority = int(priority)
    timestamp_ms = int(created_at.timestamp() * 1000)
    time_component = max(0, QUEUE_SCORE_TIME_MAX - timestamp_ms)
    return (priority * QUEUE_SCORE_TIME_SCALE) + time_component


def logic_task_create(form_data):
    """
    创建 VEO 任务

    入参:
        form_data: dict，表单数据，包含以下字段:
            prompt:      (必填, str)      提示词，去空格后长度 1~2000
            type:        (必填, str/int)   任务类型，0=图片, 1=视频
            image:       (可选, list)      图片列表，每个元素为 URL 或 Base64 字符串
            image_type:  (可选, str)       图片类型，'url' 或 'base64'，决定 image 列表中图片的类型
            gen_type:    (可选, str/int)   生成视频类型，0=帧, 1=素材
            model_type:  (可选, str/int)   生成视频模型，0=lite, 1=fast
            priority:    (可选, str/int)   优先级，正整数，越大越先执行，不传使用默认值
            proportion:  (可选, str/int)   宽高比，0=9:16, 1=16:9，不传默认 0
            video_time:  (可选, str/int)   视频时长，单位秒，可选值 4/6/8，默认 8

    出参:
        (code, error, result, req_info)
        code:     1=成功, 0=失败
        error:    成功时为 {}, 失败时为 {'code': xxx, 'message': xxx}
        result:   成功时为 {'task_id': 'uuid'}, 失败时为 None
        req_info: 预留，为 None

    错误码:
        10001: 参数校验失败，缺少必填参数（prompt 缺失/为空/超长）
        10002: type 非法，必须为 0 或 1
        10003: image 格式不支持
        10004: image 解码后超过 10MB
        10005: gen_type 非法，必须为 0 或 1
        10006: model_type 非法，必须为 0 或 1
        10007: image_type 非法，必须为 'url' 或 'base64'
        10008: priority 非法，必须为正整数
        10009: proportion 非法，必须为 0（9:16）或 1（16:9）
        10010: video_time 非法，必须为 4、6 或 8
        20001: 任务创建失败（MongoDB 写入异常）
        20002: 任务入队失败（Redis 异常，会自动回滚 MongoDB 记录）
    """
    prompt = form_data.get('prompt')
    task_type = form_data.get('type')
    image = form_data.get('image')
    image_type = form_data.get('image_type')
    gen_type = form_data.get('gen_type')
    model_type = form_data.get('model_type')
    priority = form_data.get('priority')
    proportion = form_data.get('proportion')
    video_time = form_data.get('video_time')

    try:
        assert isinstance(prompt, str) and prompt.strip()
    except Exception:
        return 0, Error.PARAMS_REQUIRED_ERROR, None, None

    prompt = prompt.strip()
    try:
        assert 1 <= len(prompt) <= MAX_PROMPT_LENGTH
    except Exception:
        return 0, Error.PARAMS_REQUIRED_ERROR, None, None

    task_type, ok = _validate_task_type(task_type)
    if not ok:
        return 0, Error.PARAMS_TYPE_ERROR, None, None

    if gen_type is not None:
        gen_type, ok = _validate_gen_type(gen_type)
        if not ok:
            return 0, Error.PARAMS_GEN_TYPE_ERROR, None, None

    if model_type is not None:
        model_type, ok = _validate_model_type(model_type)
        if not ok:
            return 0, Error.PARAMS_MODEL_TYPE_ERROR, None, None

    if image_type is not None:
        image_type, ok = _validate_image_type(image_type)
        if not ok:
            return 0, Error.IMAGE_TYPE_ERROR, None, None

    if priority is not None:
        priority, ok = _validate_priority(priority)
        if not ok:
            return 0, Error.PRIORITY_ERROR, None, None

    proportion, ok = _validate_proportion(proportion)
    if not ok:
        return 0, Error.PROPORTION_ERROR, None, None

    video_time, ok = _validate_video_time(video_time)
    if not ok:
        return 0, Error.VIDEO_TIME_ERROR, None, None

    image_valid, image_or_error = _validate_image_list(image)
    if not image_valid:
        return 0, image_or_error, None, None
    image_list = image_or_error

    if image_list and image_type is None:
        first_img = image_list[0]
        image_type = IMAGE_TYPE_URL if first_img.startswith(('http://', 'https://')) else IMAGE_TYPE_BASE64

    if not image_list:
        image_type = None

    task_id = str(uuid.uuid4())
    task_doc = _build_task_doc(task_id, prompt, task_type, gen_type, model_type, priority, proportion, video_time, image_list, image_type)

    try:
        TaskRecord.p_col.update_one(
            {TaskRecord.Field._id: task_id},
            {'$set': task_doc},
            upsert=True,
        )
    except Exception:
        logger.exception('task create mongo upsert failed')
        return 0, Error.TASK_CREATE_FAIL, None, None

    now = task_doc[TaskRecord.Field.created_at]
    effective_priority = priority if priority is not None else task_service_queue_default_priority
    queue_payload = _build_queue_payload(task_id, prompt, task_type, gen_type, model_type, priority, proportion, video_time, image_list, image_type)
    queue_score = _build_queue_score(effective_priority, now)

    try:
        task_service_queue_client.zadd(
            task_service_queue_key,
            {
                json.dumps(queue_payload, ensure_ascii=False):
                queue_score
            }
        )
    except Exception:
        logger.exception('task create redis push failed')
        TaskRecord.p_col.delete_one({TaskRecord.Field._id: task_id})
        return 0, Error.TASK_QUEUE_FAIL, None, None

    return 1, {}, {'task_id': task_id}, None


def logic_task_status(task_id):
    """
    查询 VEO 任务状态

    入参:
        task_id: str，任务 ID，必须为 UUID 格式

    出参:
        (code, error, result, req_info)
        code:     1=成功, 0=失败
        error:    成功时为 {}, 失败时为 {'code': xxx, 'message': xxx}
        result:   成功时为任务详情 dict，失败时为 None
        req_info: 预留，为 None

    result 字段说明:
        task_id:      任务 ID
        msg:          任务状态描述
        task_status:  任务状态枚举，'pending' / 'processing' / 'completed' / 'failed'
        type:         任务类型，0=图片, 1=视频
        gen_type:     生成视频类型，0=帧, 1=素材
        model_type:   生成视频模型，0=lite, 1=fast
        cos_url:      COS 存储地址
        cos_key:      COS 对象 key
        mime:         文件 MIME 类型
        file_md5:     文件 MD5
        filesize:     文件大小（KB）
        video_time:   视频时长（秒）
        created_at:   创建时间，格式 YYYY-MM-DD HH:MM:SS
        updated_at:   更新时间，格式 YYYY-MM-DD HH:MM:SS
        error_msg:    错误信息（仅 task_status 为 'failed' 时返回）

    错误码:
        10001: task_id 缺失、为空或格式不正确
        30001: 任务 ID 不存在
        30002: 查询失败（MongoDB 异常）
    """
    try:
        assert isinstance(task_id, str) and task_id.strip()
    except Exception:
        return 0, Error.PARAMS_REQUIRED_ERROR, None, None

    task_id = task_id.strip()
    try:
        assert UUID_PATTERN.match(task_id)
    except Exception:
        return 0, Error.PARAMS_REQUIRED_ERROR, None, None

    try:
        task_info = TaskRecord.s_col.find_one(
            {TaskRecord.Field._id: task_id},
            [
                TaskRecord.Field.msg,
                TaskRecord.Field.task_status,
                TaskRecord.Field.task_type,
                TaskRecord.Field.gen_type,
                TaskRecord.Field.model_type,
                TaskRecord.Field.cos_url,
                TaskRecord.Field.cos_key,
                TaskRecord.Field.mime,
                TaskRecord.Field.file_md5,
                TaskRecord.Field.filesize,
                TaskRecord.Field.video_time,
                TaskRecord.Field.created_at,
                TaskRecord.Field.updated_at,
                TaskRecord.Field.error_msg,
            ]
        )
    except Exception:
        logger.exception('task status mongo query failed')
        return 0, Error.TASK_QUERY_FAIL, None, None

    if not task_info:
        return 0, Error.TASK_ID_NOT_FOUND, None, None

    result = {
        'task_id': task_id,
        'msg': task_info.get(TaskRecord.Field.msg),
        'task_status': task_info.get(TaskRecord.Field.task_status),
        'type': task_info.get(TaskRecord.Field.task_type),
        'gen_type': task_info.get(TaskRecord.Field.gen_type),
        'model_type': task_info.get(TaskRecord.Field.model_type),
        'cos_url': task_info.get(TaskRecord.Field.cos_url),
        'cos_key': task_info.get(TaskRecord.Field.cos_key),
        'mime': task_info.get(TaskRecord.Field.mime),
        'file_md5': task_info.get(TaskRecord.Field.file_md5),
        'filesize': task_info.get(TaskRecord.Field.filesize),
        'video_time': task_info.get(TaskRecord.Field.video_time),
        'created_at': datetime2string(task_info.get(TaskRecord.Field.created_at))
        if task_info.get(TaskRecord.Field.created_at) else None,
        'updated_at': datetime2string(task_info.get(TaskRecord.Field.updated_at))
        if task_info.get(TaskRecord.Field.updated_at) else None,
    }

    current_status = task_info.get(TaskRecord.Field.task_status)
    if current_status == TASK_STATUS_FAILED:
        result['error_msg'] = task_info.get(TaskRecord.Field.error_msg)

    return 1, {}, result, None
