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

import click
from pymongo import UpdateOne
from tqdm import tqdm

from apps.model.medical.check import Check, InnerCheck
from apps.model.medical.disease import Disease, InnerDisease
from apps.model.medical.medical_info import MedicalInfo
from apps.model.medical.treatment import Treatment, InnerTreatment
from apps.model.medical.vaccine import Vaccine, InnerVaccine
from scripts.data_processor.medical_info.supply_data.department_config import DEPARTMENT_CONFIG

supply_data_dir = Path(__file__).parent.joinpath('supply_data')

disease_supply_data = {}
with open(supply_data_dir.joinpath('disease.json'), 'r', encoding='utf-8') as f:
    for line in f:
        doc = json.loads(line)
        disease_supply_data[doc['_id']] = doc

check_supply_data = {}
with open(supply_data_dir.joinpath('check.json'), 'r', encoding='utf-8') as f:
    for line in f:
        doc = json.loads(line)
        check_supply_data[doc['_id']] = doc

vaccine_supply_data = {}
with open(supply_data_dir.joinpath('vaccine.json'), 'r', encoding='utf-8') as f:
    for line in f:
        doc = json.loads(line)
        vaccine_supply_data[doc['_id']] = doc

treatment_supply_data = {}
with open(supply_data_dir.joinpath('treatment.json'), 'r', encoding='utf-8') as f:
    for line in f:
        doc = json.loads(line)
        treatment_supply_data[doc['_id']] = doc
        

department_mapping = {}
for faculty in DEPARTMENT_CONFIG:
    for subfaculty in faculty.get("secondFacultyList", []):
        department_mapping[subfaculty["secfacultyName"]] = faculty["facultyName"]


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
        # ops = list()
        # for doc in docs:
        #     ops.append(UpdateOne(
        #         {"_id": doc.pop("_id")},
        #         {"$set": doc},
        #         upsert=True
        #     ))
        # MedicalInfo.p_col.bulk_write(ops)
        MedicalInfo.es_connector.upsert(docs)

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
    """疾病表入库"""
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
            department_list = []
            for i in doc[InnerDisease.Field.diseaseDepartment]:
                department = {}
                if i['name'] in department_mapping:
                    department['facultyName'] = department_mapping[i['name']]
                    department['secfacultyName'] = i['name']
                else:
                    department['facultyName'] = i['name']
                
                if department:
                    department_list.append(department)

            if department_list:
                new_doc[MedicalInfo.Field.medicalDepartmentList] = department_list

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


class CheckImporter(BaseImporter):
    """检查表入库"""
    def __init__(self):
        super().__init__(InnerCheck, Check)

    def process_medical_info(self, doc):
        supply_data = check_supply_data.get(doc['_id'], {})

        new_doc = {
            MedicalInfo.Field._id: doc['_id'],
            MedicalInfo.Field.medicalType: '检查',
        }

        # 检查名称
        if doc.get(InnerCheck.Field.checkName):
            new_doc[MedicalInfo.Field.medicalName] = doc[InnerCheck.Field.checkName]

        # 检查别名
        if supply_data.get('checkAlias'):
            new_doc[MedicalInfo.Field.medicalAlias] = '、'.join(supply_data['checkAlias'])

        # 就诊科室
        if doc.get(InnerCheck.Field.checkDepartmentList):
            department_list = []
            for name in doc[InnerCheck.Field.checkDepartmentList]:
                department = {}
                if name in department_mapping:
                    department['facultyName'] = department_mapping[name]
                    department['secfacultyName'] = name
                else:
                    department['facultyName'] = name

                if department:
                    department_list.append(department)

            if department_list:
                new_doc[MedicalInfo.Field.medicalDepartmentList] = department_list

        # 相关疾病
        if doc.get(InnerCheck.Field.checkDiseaseRelatedList):
            new_doc[MedicalInfo.Field.relatedDisease] = '、'.join(i['name'] for i in doc[InnerCheck.Field.checkDiseaseRelatedList])

        # 检查部位
        if doc.get(InnerCheck.Field.checkBody):
            new_doc[MedicalInfo.Field.checkBody] = doc[InnerCheck.Field.checkBody]

        # 简介
        if doc.get(InnerCheck.Field.checkIntroduction):
            new_doc[MedicalInfo.Field.medicalIntroduction] = doc[InnerCheck.Field.checkIntroduction]

        return new_doc

    def process_doc(self, doc):
        new_doc = {}
        for field in [
            Check.Field._id,
            Check.Field.checkName,
            Check.Field.checkDepartmentList,
            Check.Field.checkDisease,
            Check.Field.checkBody,
            Check.Field.checkIntroduction,
            Check.Field.checkPurpose,
            Check.Field.checkPrepare,
            Check.Field.checkMethod,
            Check.Field.checkTaboo,
            Check.Field.checkRisk,
            Check.Field.checkDiseaseRelatedList,
            Check.Field.checkHospitalList,
        ]:
            if doc.get(field):
                new_doc[field] = doc[field]

        # 补充数据
        supply_data = check_supply_data.get(doc['_id'], {})
        # 别名
        if supply_data.get('checkAlias'):
            new_doc[Check.Field.checkAlias] = '、'.join(supply_data['checkAlias'])
        # 相关治疗
        if supply_data.get('checkTreatmentRelatedList'):
            # 过滤没名称的相关治疗
            treatment_list = [
                i for i in supply_data['checkTreatmentRelatedList'] if i.get('name')
            ]
            if treatment_list:
                new_doc[Check.Field.checkTreatmentRelatedList] = treatment_list

        return new_doc


class VaccineImporter(BaseImporter):
    """疫苗表入库"""
    def __init__(self):
        super().__init__(InnerVaccine, Vaccine)


    def process_medical_info(self, doc):
        supply_data = vaccine_supply_data.get(doc['_id'], {})

        new_doc = {
            MedicalInfo.Field._id: doc['_id'],
            MedicalInfo.Field.medicalType: '疫苗',
        }

        # 疫苗名称
        if doc.get(InnerVaccine.Field.vaccineName):
            new_doc[MedicalInfo.Field.medicalName] = doc[InnerVaccine.Field.vaccineName]

        # 接种对象
        if supply_data.get('vaccineRecipient'):
            new_doc[MedicalInfo.Field.vaccineRecipient] = supply_data['vaccineRecipient']

        # 接种部位
        if supply_data.get('vaccineInjSiteList'):
            new_doc[MedicalInfo.Field.vaccineInjSite] = '、'.join(supply_data['vaccineInjSiteList'])

        # 接种方式
        if supply_data.get('vaccineInjModeList'):
            new_doc[MedicalInfo.Field.vaccineInjMode] = '、'.join(supply_data['vaccineInjModeList'])

        # 接种次数
        if supply_data.get('vaccineInjCount'):
            new_doc[MedicalInfo.Field.vaccineInjCount] = supply_data['vaccineInjCount']

        # 简介
        if doc.get(InnerVaccine.Field.vaccineIntroduction):
            new_doc[MedicalInfo.Field.medicalIntroduction] = doc[InnerVaccine.Field.vaccineIntroduction]
        
        # 就诊科室
        if supply_data.get('vaccineDepartmentList'):
            department_list = []
            for name in supply_data['vaccineDepartmentList']:
                department = {}
                if name in department_mapping:
                    department['facultyName'] = department_mapping[name]
                    department['secfacultyName'] = name
                else: 
                    department['facultyName'] = name
                
                if department:
                    department_list.append(department)

            if department_list:
                new_doc[MedicalInfo.Field.medicalDepartmentList] = department_list

        return new_doc

    def process_doc(self, doc):
        new_doc = {}
        for field in [
            Vaccine.Field._id,
            Vaccine.Field.vaccineName,
            Vaccine.Field.vaccineIntroduction,
            Vaccine.Field.vaccineEfficacy,
            Vaccine.Field.vaccineGuidance,
            Vaccine.Field.vaccineReaction,
            Vaccine.Field.vaccineTaboo,
            Vaccine.Field.vaccinePrecautions,
        ]:
            if doc.get(field):
                new_doc[field] = doc[field]

        # 补充数据
        supply_data = vaccine_supply_data.get(doc['_id'], {})
        # 接种对象
        if supply_data.get('vaccineRecipient'):
            new_doc[Vaccine.Field.vaccineRecipient] = supply_data['vaccineRecipient']

        # 接种部位
        if supply_data.get('vaccineInjSiteList'):
            new_doc[Vaccine.Field.vaccineInjSite] = '、'.join(supply_data['vaccineInjSiteList'])

        # 接种方式
        if supply_data.get('vaccineInjModeList'):
            new_doc[Vaccine.Field.vaccineInjMode] = '、'.join(supply_data['vaccineInjModeList'])

        # 接种次数
        if supply_data.get('vaccineInjCount'):
            new_doc[Vaccine.Field.vaccineInjCount] = supply_data['vaccineInjCount']

        return new_doc


class TreatmentImporter(BaseImporter):
    """治疗表入库"""
    def __init__(self):
        super().__init__(InnerTreatment, Treatment)

    def process_medical_info(self, doc):
        supply_data = treatment_supply_data.get(doc['_id'], {})

        new_doc = {
            MedicalInfo.Field._id: doc['_id'],
            MedicalInfo.Field.medicalType: '治疗',
        }

        # 治疗名称
        if doc.get(InnerTreatment.Field.treatmentName):
            new_doc[MedicalInfo.Field.medicalName] = doc[InnerTreatment.Field.treatmentName]

        # 就诊科室
        if doc.get(InnerTreatment.Field.treatmentDepartmentList):
            department_list = []
            for name in doc[InnerTreatment.Field.treatmentDepartmentList]:
                department = {}
                if name in department_mapping:
                    department['facultyName'] = department_mapping[name]
                    department['secfacultyName'] = name
                else: 
                    department['facultyName'] = name
                
                if department:
                    department_list.append(department)

            if department_list:
                new_doc[MedicalInfo.Field.medicalDepartmentList] = department_list

        # 相关疾病
        if doc.get(InnerTreatment.Field.treatmentDiseaseRelatedList):
            new_doc[MedicalInfo.Field.relatedDisease] = '、'.join(i['name'] for i in doc[InnerTreatment.Field.treatmentDiseaseRelatedList])

        # 并发症
        if supply_data.get('treatmentComplicationList'):
            new_doc[MedicalInfo.Field.medicalComplications] = '、'.join(supply_data['treatmentComplicationList'])

        # 术前检查
        if supply_data.get('treatmentPreCheckList'):
            new_doc[MedicalInfo.Field.treatmentPreCheck] = '、'.join(supply_data['treatmentPreCheckList'])

        # 简介
        if doc.get(InnerTreatment.Field.treatmentIntroduction):
            new_doc[MedicalInfo.Field.medicalIntroduction] = doc[InnerTreatment.Field.treatmentIntroduction]

        return new_doc

    def process_doc(self, doc):
        new_doc = {}
        for field in [
            Treatment.Field._id,
            Treatment.Field.treatmentName,
            Treatment.Field.treatmentDepartmentList,
            Treatment.Field.treatmentDisease,
            Treatment.Field.treatmentIntroduction,
            Treatment.Field.treatmentPrepare,
            Treatment.Field.treatmentTaboo,
            Treatment.Field.treatmentRisk,
            Treatment.Field.treatmentNutritionAndDiet,
            Treatment.Field.treatmentPrecautions,
            Treatment.Field.treatmentRehabilitation,
            Treatment.Field.treatmentRegularCheck,
            Treatment.Field.treatmentDiseaseRelatedList,
            Treatment.Field.treatmentHospitalList,
        ]:
            if doc.get(field):
                new_doc[field] = doc[field]

        # 补充数据
        supply_data = treatment_supply_data.get(doc['_id'], {})

        # 并发症
        if supply_data.get('treatmentComplicationList'):
            new_doc[Treatment.Field.treatmentComplications] = '、'.join(supply_data['treatmentComplicationList'])

        # 术前检查
        if supply_data.get('treatmentPreCheckList'):
            new_doc[Treatment.Field.treatmentPreCheck] = '、'.join(supply_data['treatmentPreCheckList'])

        # 相关检查
        if supply_data.get('treatmentCheckRelatedList'):
            # 过滤没名称的相关检查
            check_list = [
                i for i in supply_data['treatmentCheckRelatedList'] if i.get('name')
            ]
            if check_list:
                new_doc[Treatment.Field.treatmentCheckRelatedList] = check_list

        return new_doc

@click.command()
@click.option('--table', type=click.Choice(['disease', 'check', 'vaccine', 'treatment', 'all']), default='all', help='选择要导入的表')
def main(table):
    importer_mapping = {
        'disease': DiseaseImporter(),
        'check': CheckImporter(),
        'vaccine': VaccineImporter(),
        'treatment': TreatmentImporter(),
    }
    importer_list = []
    if table == 'all':
        importer_list = list(importer_mapping.values())
    else:
        importer_list = [importer_mapping[table]]
    
    for importer in tqdm(importer_list, total=len(importer_list), ncols=80, position=0):
        importer.run()


if __name__ == '__main__':
    main()