# -*- coding: utf-8 -*-
"""
    city_macro_data.py
    ~~~~~~~



    :author: YangYongKeng
    :copyright: (c) 2024, Tungee
    :date created: 2024-11-30
    :python version: 3.6
"""
from apps.model.base import Base


class Yearbook(Base):
    """
        dataVersion = StringField()
        _id = StringField()
        year = IntegerField()
        province = StringField()
        city = StringField()
        GDP = FloatField()  # 国内生产总值（万元）
        primaryIndustryPercent = FloatField()  # 第一产业占GDP的比重
        secondaryIndustryPercent = FloatField()  # 第二产业占GDP的比重
        tertiaryIndustryPercent = FloatField()  # 第三产业占GDP的比重
        localBudgetRevenue = FloatField()  # 地方一般公共预算收入（万元）
        localBudgetExpenditure = FloatField()  # 地方一般公共预算支出（万元）
        scienceTechExpenditure = FloatField()  # 科学技术支出（万元）
        educationExpenditure = FloatField()  # 教育支出（万元）
        totalIndustrialOutput = FloatField()  # 工业总产值（万元）
        scaleIndustrialOutput = FloatField()  # 规模以上工业总产值（万元）
        industrialAddedValue = FloatField()  # 工业增加值（万元）
        fixedAssetInvestmentRate = FloatField()  # 固定资产投资增长（%）
        retailSalesConsumerGoods = FloatField()  # 社会消费品零售总额（万元）
        retailSalesConsumerGoodsRate = FloatField()  # 社会消费品零售总额增长（%）
        registeredPopulation = FloatField()  # 户籍人口（万人）
        registeredPopulationRate = FloatField()  # 户籍人口（万人）增长率（%）
        yearEndEmployeeNumber = FloatField()  # 年末单位从业人员数（万人）
        workingEmployeeAverageNumber = FloatField()  # 在岗职工平均人数（万人）
        workingEmployeeTotalSalary = FloatField()  # 在岗职工工资总额（万人）
        workingEmployeeAverageSalary = FloatField()  # 职工平均工资（万人）
        pensionInsuranceNumber = FloatField()  # 城镇职工基本养老保险参保人数（人）
        medicalInsuranceNumber = FloatField()  # 城镇职工基本医疗保险参保人数（人）
        unemploymentInsuranceNumber = FloatField()  # 失业保险参保人数（人）
        financialInstitutionDeposit = FloatField()  # 年末金融机构存款余额（万元）
        financialInstitutionDepositRate = FloatField()  # 年末金融机构存款余额增长率（%）
        financialInstitutionLoan = FloatField()  # 年末金融机构各项贷款余额（万元）
        financialInstitutionLoanRate = FloatField()  # 年末金融机构各项贷款余额增长率（%）
        goodsImportValue = FloatField()  # 货物进口额（万元）
        goodsImportValueRate = FloatField()  # 货物进口额增长率（%）
        goodsExportValue = FloatField()  # 货物出口额（万元）
        goodsExportValueRate = FloatField()  # 货物出口额增长率（%）

        # 教育数据
        schoolData = DictField({  # 学校数
            'higherSchool': IntegerField(),  # 高等学校数量（所）
            'middleSchool': IntegerField(),  # 普通中学数量（所）
            'primarySchool': IntegerField(),  # 普通小学数量（所）
            'secVocSchool': IntegerField(),  # 中等职业学校数量（所）
        })
        primarySchoolData = DictField({  # 普通小学
            'student': IntegerField(),  # 在校学生数量（万人）
            'teacher': IntegerField(),  # 教师数量（人）
        })
        middleSchoolData = DictField({  # 普通中学
            'student': IntegerField(),  # 在校学生数量（万人）
            'teacher': IntegerField(),  # 教师数量（人）
        })
        secVocSchoolData = DictField({  # 中等职业学校
            'student': IntegerField(),  # 在校学生数量（人）
            'teacher': IntegerField(),  # 教师数量（人）
        })
        higherSchoolData = DictField({  # 高等学校
            'student': IntegerField(),  # 在校学生数量（人）
            'teacher': IntegerField(),  # 教师数量（人）
        })

        # 医疗资源
        hospitalData = DictField({  # 医院数量
            'count': IntegerField(),  # 医院数量
            'incRate': FloatField(),  # 增长率
        })
        resourceData = DictField({  # 医院资源
            'bedNum': IntegerField(),  # 床位数量
            'doctorNum': IntegerField(),  # 执业（助理）医师数
        })
    """
    COL_NAME = 'daas_yearbook'

    class Field:
        dataVersion = 'dataVersion' 
        _id = '_id'
        year = 'year'
        province = 'province'
        city = 'city'
        GDP = 'GDP'  # 国内生产总值（万元）
        primaryIndustryPercent = 'primaryIndustryPercent'  # 第一产业占GDP的比重
        secondaryIndustryPercent = 'secondaryIndustryPercent'  # 第二产业占GDP的比重
        tertiaryIndustryPercent = 'tertiaryIndustryPercent'  # 第三产业占GDP的比重
        localBudgetRevenue = 'localBudgetRevenue'  # 地方一般公共预算收入（万元）
        localBudgetExpenditure = 'localBudgetExpenditure'  # 地方一般公共预算支出（万元）
        scienceTechExpenditure = 'scienceTechExpenditure'  # 科学技术支出（万元）
        educationExpenditure = 'educationExpenditure'  # 教育支出（万元）
        totalIndustrialOutput = 'totalIndustrialOutput'  # 工业总产值（万元）
        scaleIndustrialOutput = 'scaleIndustrialOutput'  # 规模以上工业总产值（万元）
        industrialAddedValue = 'industrialAddedValue'  # 工业增加值（万元）
        fixedAssetInvestmentRate = 'fixedAssetInvestmentRate'  # 固定资产投资增长（%）
        retailSalesConsumerGoods = 'retailSalesConsumerGoods'  # 社会消费品零售总额（万元）
        retailSalesConsumerGoodsRate = 'retailSalesConsumerGoodsRate'  # 社会消费品零售总额增长（%）
        registeredPopulation = 'registeredPopulation'  # 户籍人口（万人）
        registeredPopulationRate = 'registeredPopulationRate'  # 户籍人口（万人）增长率（%）
        yearEndEmployeeNumber = 'yearEndEmployeeNumber'  # 年末单位从业人员数（万人）
        workingEmployeeAverageNumber = 'workingEmployeeAverageNumber'  # 在岗职工平均人数（万人）
        workingEmployeeTotalSalary = 'workingEmployeeTotalSalary'  # 在岗职工工资总额（万人）
        workingEmployeeAverageSalary = 'workingEmployeeAverageSalary'  # 职工平均工资（万人）
        pensionInsuranceNumber = 'pensionInsuranceNumber'  # 城镇职工基本养老保险参保人数（人）
        medicalInsuranceNumber = 'medicalInsuranceNumber'  # 城镇职工基本医疗保险参保人数（人）
        unemploymentInsuranceNumber = 'unemploymentInsuranceNumber'  # 失业保险参保人数（人）
        financialInstitutionDeposit = 'financialInstitutionDeposit'  # 年末金融机构存款余额（万元）
        financialInstitutionDepositRate = 'financialInstitutionDepositRate'  # 年末金融机构存款余额增长率（%）
        financialInstitutionLoan = 'financialInstitutionLoan'  # 年末金融机构各项贷款余额（万元）
        financialInstitutionLoanRate = 'financialInstitutionLoanRate'  # 年末金融机构各项贷款余额增长率（%）
        goodsImportValue = 'goodsImportValue'  # 货物进口额（万元）
        goodsImportValueRate = 'goodsImportValueRate'  # 货物进口额增长率（%）
        goodsExportValue = 'goodsExportValue'  # 货物出口额（万元）
        goodsExportValueRate = 'goodsExportValueRate'  # 货物出口额增长率（%）

        # 教育数据
        schoolData = 'schoolData'  # 学校数
        primarySchoolData = 'primarySchoolData'  # 普通小学
        middleSchoolData = 'middleSchoolData'  # 普通中学
        secVocSchoolData = 'secVocSchoolData'  # 中等职业学校
        higherSchoolData = 'higherSchoolData'  # 高等学校
        # 医疗资源
        hospitalData = 'hospitalData'  # 医院数量
        resourceData = 'resourceData'  # 医院资源
