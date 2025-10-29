# -*- coding: utf-8 -*-
"""
    data_importer.py
    ~~~~~~~

    # 执行命令
    python -m scripts.data_processor.hospital.data_importer
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-10-29
    :python version: 3.8
"""
from copy import deepcopy

from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.medical.hospital import InnerHospital, Hospital
from apps.model.medical.hospital_operating_entity import HospitalOperatingEntity

BATCH_SIZE = 100


def process_doc(doc):
    """处理文档
    增加排序字段，补充额外字段

    Args:
        doc:

    Returns:

    """
    # 补充运营主体、企业id等字段
    operating_entity = HospitalOperatingEntity.s_col.find_one(doc['_id'])
    if operating_entity:
        doc.update(
            **{
                k: operating_entity[k] for k in operating_entity
                if k in [
                    HospitalOperatingEntity.Field.nameId,
                    HospitalOperatingEntity.Field.operatingEntity,
                ]
            }
        )

        # 补充字段
        for target_field, supply_field in [
            (InnerHospital.Field.hospitalContact, HospitalOperatingEntity.Field.new_hospitalContact),
            (InnerHospital.Field.hospitalAddressDetail, HospitalOperatingEntity.Field.new_hospitalAddressDetail),
            (InnerHospital.Field.hospitalProvince, HospitalOperatingEntity.Field.new_hospitalProvince),
            (InnerHospital.Field.hospitalCity, HospitalOperatingEntity.Field.new_hospitalCity),
            (InnerHospital.Field.hospitalDistrict, HospitalOperatingEntity.Field.new_hospitalDistrict),
        ]:
            if doc.get(target_field) is None and operating_entity.get(supply_field):
                doc[target_field] = operating_entity[supply_field]

        # 简介特殊处理
        if (
                doc.get(InnerHospital.Field.hospitalDesc) is None or doc.get(InnerHospital.Field.hospitalDesc) == '暂无医院简介'
        ) and operating_entity.get(HospitalOperatingEntity.Field.new_hospitalDesc):
            doc[Hospital.Field.hospitalDesc] = operating_entity[HospitalOperatingEntity.Field.new_hospitalDesc]

    # 增加业务字段
    if doc.get(InnerHospital.Field.hospitalDesc):
        doc[Hospital.Field.hasDesc] = True
    if doc.get(InnerHospital.Field.hospitalContact):
        doc[Hospital.Field.hasContact] = True
    if doc.get(InnerHospital.Field.hospitalDepartment):
        doc[Hospital.Field.hospitalDepartmentCount] = len(doc[Hospital.Field.hospitalDepartment])
    if doc.get(InnerHospital.Field.hospitalAddressDetail):
        doc[Hospital.Field.hospitalCampusCount] = len(doc[Hospital.Field.hospitalAddressDetail])

    # 获取 Field 类的所有属性字典
    field_dict = vars(Hospital.Field)

    # 过滤掉 Python 内置的特殊属性（以 '__' 开头和结尾的），剩下的就是自定义字段
    all_fields = [field for field in field_dict if not (field.startswith('__') and field.endswith('__'))]

    # 过滤所需字段
    doc = {k: doc[k] for k in doc if k in all_fields}

    return doc


def import_mongo(docs):
    ops = list()
    for doc in docs:
        d = deepcopy(doc)
        ops.append(UpdateOne(
            {"_id": d.pop("_id")},
            {"$set": d},
            upsert=True
        ))
    Hospital.p_col.bulk_write(ops)
    return



def main():
    with tqdm(
        InnerHospital.s_col.find(),
        total=InnerHospital.s_col.count_documents({}),
        ncols=100
    ) as cursor:
        docs = list()
        for doc in cursor:
            docs.append(
                process_doc(doc)
            )

            if len(docs) >= BATCH_SIZE:
                import_mongo(docs)
                docs = list()
        if docs:
            import_mongo(docs)


if __name__ == '__main__':
    main()