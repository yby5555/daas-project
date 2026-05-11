# -*- coding: utf-8 -*-
"""
    task_record.py
    ~~~~~~~~~~~~~~

    veo 任务表数据模型

    字段说明:
        _id:          任务 ID，UUID 格式
        prompt:       提示词
        type:         任务类型，0=图片, 1=视频
        image_value:  图片值列表，元素为 URL 或 Base64 字符串
        image_type:   图片类型字符串，'url' 或 'base64'，决定 image_value 列表中所有图片的类型
        gen_type:     生成视频类型，0=帧, 1=素材
        model_type:   生成视频模型，0=lite, 1=fast
        priority:     优先级，正整数，越大越先执行，不传使用默认值
        proportion:   宽高比，0=9:16, 1=16:9，默认 0
        msg:          任务状态描述，'排队中' / '执行中' / '已完成' / '失败'
        task_status:  任务状态枚举，'pending' / 'processing' / 'completed' / 'failed'
        video_url:    生成视频地址
        cos_url:      COS 存储地址
        cos_key:      COS 对象 key
        mime:         文件 MIME 类型
        file_md5:     本地文件路径的 MD5
        filesize:     文件大小，单位 KB
        video_time:   视频时长，单位秒
        created_at:   创建时间
        updated_at:   更新时间
        error_msg:    错误信息
"""
from pymongo import IndexModel

from apps.model.veo.base import VeoBase


class TaskRecord(VeoBase):
    COL_NAME = 'task_records'

    class Field:
        _id = '_id'
        prompt = 'prompt'
        task_type = 'type'
        image_value = 'image_value'
        image_type = 'image_type'
        gen_type = 'gen_type'
        model_type = 'model_type'
        priority = 'priority'
        proportion = 'proportion'
        msg = 'msg'
        task_status = 'task_status'
        video_url = 'video_url'
        cos_url = 'cos_url'
        cos_key = 'cos_key'
        mime = 'mime'
        file_md5 = 'file_md5'
        filesize = 'filesize'
        video_time = 'video_time'
        created_at = 'created_at'
        updated_at = 'updated_at'
        error_msg = 'error_msg'

    @classmethod
    def create_indexes(cls):
        INDEXES = [
            IndexModel([(cls.Field.created_at, -1)], sparse=False, background=True),
            IndexModel([(cls.Field.msg, 1)], sparse=False, background=True),
        ]
        cls.p_col.create_indexes(INDEXES)
