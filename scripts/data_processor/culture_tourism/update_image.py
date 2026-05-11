#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    update_image.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    更新部分文旅图片链接


    :author: yby
    :copyright: (c) 2025, Tungee
    :date created: 2025/10/13
    :python version: 3.6

"""
import os
import sys


sys.path.insert(0, os.getcwd())

from apps.model.culture_tourism.tourist_attraction import TouristAttraction



all_image = [{
  "taImage": "https://kuanghu-spider-1376314637.cos.ap-guangzhou.myqcloud.com/data/attachment/92397c4288953577/9f3a8c42f47e4b95.png",
  "taName": "曲沃县石桥堡红色文化景区"
},
{
  "taImage": "https://kuanghu-spider-1376314637.cos.ap-guangzhou.myqcloud.com/data/attachment/92397c4288953577/ea8c28cc2df83b77.png",
  "taName": "西双版纳南药园景区"
},
{
  "taName": "漯河市临颍县城关镇南街村",
  "taImage": "https://kuanghu-spider-1376314637.cos.ap-guangzhou.myqcloud.com/data/attachment/92397c4288953577/8ad412ff7a5776e0.png"
},
{
  "taName": "长寿区龙河镇保合村",
  "taImage": "https://kuanghu-spider-1376314637.cos.ap-guangzhou.myqcloud.com/data/attachment/92397c4288953577/183f68aac4f5950d.png"
}]


def run():
    for item in all_image:
        TouristAttraction.p_col.update_one(
            {"taName": item['taName']},
            {"$set": {"taImage": item['taImage']}},
            upsert=True
        )


if __name__ == '__main__':
    run()