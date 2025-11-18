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
import json
from pathlib import Path

from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.medical.check import Check
from apps.model.medical.disease import Disease, InnerDisease
from apps.model.medical.medical_info import MedicalInfo
from apps.model.medical.treatment import Treatment
from apps.model.medical.vaccine import Vaccine

supply_data_dir = Path(__file__).parent.joinpath('supply_data')

disease_supply_data = {}
with open(supply_data_dir.joinpath('disease.json'), 'r', encoding='utf-8') as f:
    for line in f:
        doc = json.loads(line)
        disease_supply_data[doc['_id']] = doc


class BaseImporter:
    """
    医疗资料表入库器
    """

    def __init__(self, inner_model, model, batch_size=100):
        self.inner_model = inner_model
        self.model = model
        self.batch_size = batch_size

    def process_medical_info(self, doc):
        raise NotImplementedError

    def import_medical_info(self, docs):
        ops = list()
        for doc in docs:
            ops.append(UpdateOne(
                {"_id": doc.pop("_id")},
                {"$set": doc},
                upsert=True
            ))
        MedicalInfo.p_col.bulk_write(ops)

    def process_doc(self, doc):
        raise NotImplementedError

    def import_mongo(self, docs):
        ops = list()
        for doc in docs:
            ops.append(UpdateOne(
                {"_id": doc.pop("_id")},
                {"$set": doc},
                upsert=True
            ))
        self.model.p_col.bulk_write(ops)

    def run(self):
        doc_list = list()
        medical_info_list = list()
        for doc in tqdm(
                self.inner_model.s_col.find(),
                total=self.inner_model.s_col.count_documents({}),
                ncols=80, position=1, leave=False
        ):
            doc_list.append(self.process_doc(doc))
            if len(doc_list) >= self.batch_size:
                self.import_mongo(doc_list)
                doc_list = list()

            medical_info_list.append(self.process_medical_info(doc))
            if len(medical_info_list) >= self.batch_size:
                self.import_medical_info(medical_info_list)
                medical_info_list = list()

        if doc_list:
            self.import_mongo(doc_list)

        if medical_info_list:
            self.import_medical_info(medical_info_list)


class DiseaseImporter(BaseImporter):

    def __init__(self):
        super().__init__(InnerDisease, Disease)

    def process_medical_info(self, doc):
        supply_data = disease_supply_data.get(doc['_id'], {})

        new_doc = {
            MedicalInfo.Field._id: doc['_id'],
            MedicalInfo.Field.medicalType: '疾病',
        }

        # 疾病名称
        if doc.get(InnerDisease.Field.diseaseName):
            new_doc[MedicalInfo.Field.medicalName] = doc[InnerDisease.Field.diseaseName]

        # 疾病别名
        if doc.get(InnerDisease.Field.diseaseAlias):
            new_doc[MedicalInfo.Field.medicalAlias] = doc[InnerDisease.Field.diseaseAlias]
        # elif supply_data.get('diseaseAliasList'):
        #     new_doc[MedicalInfo.Field.medicalAlias] = '、'.join(supply_data['diseaseAliasList'])

        # 就诊科室
        if doc.get(InnerDisease.Field.diseaseDepartment):
            new_doc[MedicalInfo.Field.medicalDepartmentList] = '、'.join([i['name'] for i in doc[InnerDisease.Field.diseaseDepartment]])
        # elif supply_data.get('diseaseDeptList'):
        #     new_doc[MedicalInfo.Field.medicalDepartmentList] = '、'.join(supply_data['diseaseDeptList'])

        # 并发症
        if supply_data.get('diseaseComplicationList'):
            new_doc[MedicalInfo.Field.medicalComplications] = '、'.join(supply_data['diseaseComplicationList'])

        # 高发人群
        if supply_data.get('diseaseProneGroup'):
            new_doc[MedicalInfo.Field.diseaseProneGroup] = supply_data['diseaseProneGroup']

        # 简介
        if doc.get(InnerDisease.Field.diseaseIntroduction):
            new_doc[MedicalInfo.Field.medicalIntroduction] = doc[InnerDisease.Field.diseaseIntroduction]
        # elif supply_data.get('diseaseOverview'):
        #     new_doc[MedicalInfo.Field.medicalIntroduction] = supply_data['diseaseOverview']

        return new_doc

    def process_doc(self, doc):
        new_doc = {}
        for field in [
            Disease.Field._id,
            Disease.Field.diseaseName,
            Disease.Field.diseaseAlias,
            Disease.Field.diseaseDepartment,
            Disease.Field.diseaseIntroduction,
            Disease.Field.diseaseCauses,
            Disease.Field.diseaseSymptoms,
            Disease.Field.diseasePrevention,
            Disease.Field.diseaseExaminations,
            Disease.Field.diseaseTreatment,
            Disease.Field.diseaseRelatedList,
            Disease.Field.diseaseRelatedCheckList,
            Disease.Field.diseaseCheckHospitalList,
        ]:
            if doc.get(field):
                new_doc[field] = doc[field]

        # 补充数据
        supply_data = disease_supply_data.get(doc['_id'], {})
        # 高发人群
        if supply_data.get('diseaseProneGroup'):
            new_doc[Disease.Field.diseaseProneGroup] = supply_data['diseaseProneGroup']

        return new_doc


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

    new_doc[MedicalInfo.Field.medicalType] = '检查'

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

    new_doc[MedicalInfo.Field.medicalType] = '治疗'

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

    new_doc[MedicalInfo.Field.medicalType] = '疫苗'

    return new_doc


def main():
    importer_list = [
        DiseaseImporter()
    ]
    for importer in tqdm(importer_list, total=len(importer_list), ncols=80, position=0):
        importer.run()


if __name__ == '__main__':
    main()