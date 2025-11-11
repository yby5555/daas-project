# -*- coding: utf-8 -*-
"""
    data_importer.py
    ~~~~~~~
    
    # 执行命令
    python -m scripts.data_processor.medical_info.data_importer
    
    :author: YangYongKeng
    :copyright: (c) 2025, Tungee
    :date created: 2025-11-10
    :python version: 3.8
"""

from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.medical.check import Check
from apps.model.medical.disease import Disease
from apps.model.medical.medical_info import MedicalInfo
from apps.model.medical.treatment import Treatment
from apps.model.medical.vaccine import Vaccine


class BaseImporter:
    """
    医疗资料表入库器
    """

    def __init__(self, model, process_method, batch_size=100):
        self.model = model
        self.process_method = process_method
        self.batch_size = batch_size

    def import_mongo(self, docs):
        ops = list()
        for doc in docs:
            ops.append(UpdateOne(
                {"_id": doc.pop("_id")},
                {"$set": doc},
                upsert=True
            ))
        MedicalInfo.p_col.bulk_write(ops)

    def process_doc(self, doc):
        return self.process_method(doc)

    def run(self):
        docs = list()
        for doc in tqdm(self.model.s_col.find(), total=self.model.s_col.count_documents({}), ncols=80, position=1, leave=False):
            docs.append(
                self.process_doc(doc)
            )
            if len(docs) >= self.batch_size:
                self.import_mongo(docs)
                docs = list()
        if docs:
            self.import_mongo(docs)


def check_process_method(doc):
    """
    检查表处理方法

    Args:
        doc:

    Returns:

    """
    new_doc = {
        MedicalInfo.Field._id: doc['_id']
    }

    field_mapping = {
        Check.Field.checkDepartmentList: MedicalInfo.Field.medicalDepartmentList,
        Check.Field.checkName: MedicalInfo.Field.medicalName,
        Check.Field.checkIntroduction: MedicalInfo.Field.medicalIntroduction,
        Check.Field.checkDiseaseRelatedList: MedicalInfo.Field.diseaseRelatedList,
    }

    for export_field, import_field in field_mapping.items():
        if doc.get(export_field):
            new_doc[import_field] = doc[export_field]

    new_doc[MedicalInfo.Field.medicalType] = Check.COL_NAME

    return new_doc


def disease_process_method(doc):
    """
    疾病表处理方法

    Args:
        doc:

    Returns:

    """
    new_doc = {
        MedicalInfo.Field._id: doc['_id']
    }

    field_mapping = {
        Disease.Field.diseaseName: MedicalInfo.Field.medicalName,
        Disease.Field.diseaseAlias: MedicalInfo.Field.medicalAlias,
        Disease.Field.diseaseIntroduction: MedicalInfo.Field.medicalIntroduction,
        Disease.Field.diseaseRelatedList: MedicalInfo.Field.diseaseRelatedList,
    }
    for export_field, import_field in field_mapping.items():
        if doc.get(export_field):
            new_doc[import_field] = doc[export_field]

    if doc.get(Disease.Field.diseaseClassification):
        new_doc[MedicalInfo.Field.medicalDepartmentList] = [i['first_class'] for i in doc[Disease.Field.diseaseClassification]]

    new_doc[MedicalInfo.Field.medicalType] = Disease.COL_NAME

    return new_doc


def treatment_process_method(doc):
    """
    治疗表处理方法

    Args:
        doc:

    Returns:

    """
    new_doc = {
        MedicalInfo.Field._id: doc['_id']
    }

    field_mapping = {
        Treatment.Field.treatmentName: MedicalInfo.Field.medicalName,
        Treatment.Field.treatmentDepartmentList: MedicalInfo.Field.medicalDepartmentList,
        Treatment.Field.treatmentIntroduction: MedicalInfo.Field.medicalIntroduction,
        Treatment.Field.treatmentDiseaseRelatedList: MedicalInfo.Field.diseaseRelatedList,
    }
    for export_field, import_field in field_mapping.items():
        if doc.get(export_field):
            new_doc[import_field] = doc[export_field]

    new_doc[MedicalInfo.Field.medicalType] = Treatment.COL_NAME

    return new_doc


def vaccine_process_method(doc):
    """
    疫苗表处理方法

    Args:
        doc:

    Returns:

    """
    new_doc = {
        MedicalInfo.Field._id: doc['_id']
    }

    field_mapping = {
        Vaccine.Field.vaccineName: MedicalInfo.Field.medicalName,
        Vaccine.Field.vaccineIntroduction: MedicalInfo.Field.medicalIntroduction,
    }
    for export_field, import_field in field_mapping.items():
        if doc.get(export_field):
            new_doc[import_field] = doc[export_field]

    new_doc[MedicalInfo.Field.medicalType] = Vaccine.COL_NAME

    return new_doc


def main():
    importer_list = [
        BaseImporter(model=Check, process_method=check_process_method),
        BaseImporter(model=Disease, process_method=disease_process_method),
        BaseImporter(model=Treatment, process_method=treatment_process_method),
        BaseImporter(model=Vaccine, process_method=vaccine_process_method),
    ]
    for importer in tqdm(importer_list, total=len(importer_list), ncols=80, position=0):
        importer.run()


if __name__ == '__main__':
    main()