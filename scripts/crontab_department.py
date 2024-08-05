import sys
import os

from pymongo import DESCENDING
sys.path.insert(0, os.getcwd())

from apps.logic.department import refresh_department
from apps.model.zhongdian_department import ZhongdianDepartment

if __name__ == "__main__":
    company_id = sys.argv[1]
    zhongdian_department = list(ZhongdianDepartment.s_col.find().sort(ZhongdianDepartment.UPDATE_TIME, DESCENDING).limit(1))
    if not zhongdian_department:
        exit(0)


    zhongdian_department = zhongdian_department[0]
    if zhongdian_department.get(ZhongdianDepartment.IS_UPDATE, None):
        exit(0)
    # 处理部门数据
    department_list = list()
    try:
        for i in zhongdian_department[ZhongdianDepartment.DEPARTMENT_DATA]:
            if 'organEntity' not in i:
                print('data error: %s' % (str(i)))
                break

            department_id = i['organEntity']['id']
            super_department_id = i['organEntity']['parentId']
            name = i['organEntity']['organName']

            department_list.append((department_id, name, super_department_id))
    except Exception as e:
        print(e)

    ok, err = refresh_department(company_id, department_list, dict())
    if ok:
        ZhongdianDepartment.p_col.update_one(
                {ZhongdianDepartment.ID: zhongdian_department[ZhongdianDepartment.ID]},
                {'$set': {ZhongdianDepartment.IS_UPDATE: True}}
                )
    
