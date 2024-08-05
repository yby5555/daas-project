import sys
import os
import string
from random import sample

import pandas
sys.path.insert(0, os.getcwd())

from apps.logic.department import refresh_user

if __name__ == "__main__":
    data_path = sys.argv[1]
    company_id = sys.argv[2]
    user_data = pandas.read_excel(data_path, sheet_name='员工')

    user_dict = dict()
    for i in user_data.itertuples():
        password = ''.join( sample(string.ascii_uppercase + string.digits, 32))
        user_dict.setdefault(str(i.手机号), {'name': i.姓名, 'department': set(), 'password': password})
        user_dict[str(i.手机号)]['department'].add(str(i.部门ID))

    refresh_user(company_id, user_dict)

