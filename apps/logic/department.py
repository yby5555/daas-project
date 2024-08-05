"""部门逻辑"""
from copy import deepcopy
from datetime import datetime
import string


from ..logic.company_user import logic_create_company_user 
from ..logic.individual_user import logic_create_indi_user
from ..logic.organization import logic_add_dept_to_org, logic_update_user_superiors

from ..model.backup import Backup
from ..model.company import Company
from ..model.company_user import CompanyUser
from ..model.department import Department
from ..model.individual_user import IndividualUser
from ..model.organization import Organization
from ..model.role import Role
from ..utils.common import get_chinese_name_pinyin

from .tp_api.tungee_paas import PaasApi


class Tree(object):
    """ Tree base class"""

    def __init__(self, tree, tree_name):
        self.tree = deepcopy(tree)
        self.tree_name = tree_name

    def check_duplication(self):
        """
        Check whether has duplicate ids
        :return is_duplicated:
        """
        ids = self.__get_tree_ids(self.tree)
        if len(ids) != len(list(set(ids))):
            return True
        return False

    def is_exists(self, _id):
        """
        Check if node id exists
        :param _id:
        :return:
        """
        ids = self.__get_tree_ids(self.tree)
        return _id in ids

    def get_tree_ids(self):
        return self.__get_tree_ids(self.tree)

    def __get_tree_ids(self, tree):
        ids = list()
        for node in tree:
            _id = node['_id']
            sub_tree = node[self.tree_name]
            ids.append(_id)
            ids.extend(self.__get_tree_ids(sub_tree))

        return ids

    def find_superior(self, tree, s_id):
        """ Find superior"""
        for node in tree:
            _id = node['_id']
            sub_tree = node[self.tree_name]
            if s_id == _id:
                return node
            sub_node = self.find_superior(sub_tree, s_id)
            if sub_node:
                return sub_node

        return None

    def get_sub_ids(self, s_id):
        """
        :param s_id:
        :return ids:
        """
        return self.__get_sub_ids_recursive(self.tree, s_id)

    def __get_sub_ids_recursive(self, tree, s_id):
        """
        :param tree:
        :param s_id:
        :return:
        """
        ids = list()
        for node in tree:
            _id = node['_id']
            sub_tree = node[self.tree_name]
            if _id == s_id:
                ids.extend(self.__get_tree_ids(sub_tree))
            else:
                ids.extend(self.__get_sub_ids_recursive(sub_tree, s_id))

        return ids


class DepartmentTree(Tree):
    """ Department Tree"""

    def __init__(self, tree):
        super(DepartmentTree, self).__init__(tree, 'department_tree')

    def remove_from_tree(self, r_id):
        """
        :param r_id:
        :return rm_count: if rm_count >= 1, means remove id successfully
        """
        new_tree, rm_count = self.__remove_recursive(self.tree, r_id)

        if rm_count >= 1:
            self.tree = new_tree

        return rm_count

    def add_to_tree(self, n_id, s_id):
        """
        Add id to tree
        :param n_id:
        :param s_id:
        :return err_code:
            0: successful
            1: superior not found
        """
        if self.is_exists(n_id):
            return 0
        if s_id:
            s_node = self.find_superior(self.tree, s_id)
            if not s_node:
                return 1
            s_node[self.tree_name].append({
                '_id': n_id,
                self.tree_name: []
            })
        else:
            self.tree.append({
                '_id': n_id,
                self.tree_name: []
            })

        return 0

    def __remove_recursive(self, tree, r_id):
        """
        :param tree:
        :param r_id:
        :return:
        """
        new_tree = list()
        rm_count = 0
        for node in tree:
            _id = node['_id']
            sub_tree = node[self.tree_name]
            if _id == r_id:
                rm_count += 1
                continue
            new_sub_tree, sub_rm_count = self.__remove_recursive(sub_tree, r_id)
            new_node = {
                '_id': _id,
                self.tree_name: new_sub_tree
            }
            new_tree.append(new_node)
            rm_count += sub_rm_count

        return new_tree, rm_count

    def find_level_one_id(self, d_id):
        """
        找出d_id的一级部门id
        :param d_id:
        :return:
        """
        for node in self.tree:
            level_one_id = node['_id']
            if level_one_id == d_id:
                return level_one_id
            sub_tree = node[self.tree_name]
            find_id = self.__find_level_one_id_recursive(
                sub_tree, d_id, level_one_id)
            if find_id:
                return find_id

        return None

    def __find_level_one_id_recursive(self, tree, d_id, level_one_id):
        """
        递归查找一级部门id
        :param tree:
        :param d_id:
        :param level_one_id:
        :return:
        """
        for node in tree:
            _id = node['_id']
            sub_tree = node[self.tree_name]
            if _id == d_id:
                return level_one_id
            find_id = self.__find_level_one_id_recursive(
                sub_tree, d_id, level_one_id)
            if find_id:
                return find_id

        return None


def logic_get_department_tree(company_id):
    """
    获取公司部门树
    :param company_id:

    :return department_tree:
        return None, None, None
    """
    department_tree = Organization.get_department_tree(company_id)

    tree = DepartmentTree(department_tree)
    department_ids = tree.get_tree_ids()

    departments = list(Department.s_col.find(
        {Department.ID: {'$in': department_ids}},
        [
            Department.ID,
            Department.NAME,
            Department.LEVEL,
            Department.HEADER_IDS,
        ]
    ))

    # 获取部门人数
    cursor = CompanyUser.s_col.find(
        {
            CompanyUser.COMPANY_ID: company_id,
            CompanyUser.STATUS: CompanyUser.Status.NORMAL
        },
        [CompanyUser.DEPARTMENT_IDS]
    )
    department_company_user_id_dict = dict()
    total_count = 0
    for company_user in cursor:
        total_count = total_count + 1
        department_ids = company_user.get(CompanyUser.DEPARTMENT_IDS, list())
        if department_ids:
            for department_id in department_ids:
                department_company_user_id_dict.setdefault(department_id, set())
                department_company_user_id_dict[department_id].add(company_user[CompanyUser.ID])

    def fill_tree(d_tree, rtn_d_tree, ds_dict):
        """ Fill tree with department name"""
        for d in d_tree:
            _id = d['_id']
            sub_d_tree = d['department_tree']
            rtn_d = ds_dict.get(_id)
            if rtn_d:
                rtn_d['department_tree'] = []
                rtn_d_tree['department_tree'].append(rtn_d)
                fill_tree(sub_d_tree, rtn_d, ds_dict)

    def get_department_count(department_tree, departments_dict):
        all_department_members_set = set()
        for department_tree_obj in department_tree:
            department_id = department_tree_obj['_id']

            dept = departments_dict.get(department_id)
            if not dept:
                continue

            department_members_set = set()
            department_members_set.update(
                department_company_user_id_dict.get(department_id, list())
            )
            sub_department_set = get_department_count(department_tree_obj['department_tree'], departments_dict=departments_dict)
            department_members_set.update(sub_department_set)

            department_tree_obj['count'] = len(department_members_set)
            department_tree_obj['type'] = 'department'
            all_department_members_set.update(department_members_set)

        return all_department_members_set

    rtn_d_tree_dict = {'department_tree': []}
    departments_dict = {_['_id']: _ for _ in departments}
    fill_tree(department_tree, rtn_d_tree_dict, departments_dict)

    # 获取部门数量
    department_tree = rtn_d_tree_dict['department_tree']
    get_department_count(department_tree, departments_dict)
    return department_tree, total_count

def logic_create_department(company_id, name, superior_id, department_id):
    """
    创建部门
    :return result:
        err_code:
            0: 操作成功
            1: 上级部门不存在
            2: 部门已存在
            3: 操作失败
            4: 更新锁冲突，已有其他人正在操作部门
        msg:
        doc_id:
    """
    result = {
        'err_code': 0,
        'msg': '操作成功',
        'doc_id': None
    }
    if superior_id:
        superior = Department.s_col.find_one(
                {Department.ID: superior_id},
                [Department.COMPANY_ID, Department.LEVEL]
                )
        if not superior:
            result['err_code'] = 1
            result['msg'] = '上级部门不存在'
            return result
        if superior[Department.COMPANY_ID] != company_id:
            result['err_code'] = 1
            result['msg'] = '上级部门不存在'
            return result
    else:
        superior = None

    # 判断是否有同名的部门
    # if Department.p_col.find_one(
    #         {Department.COMPANY_ID: company_id, Department.NAME: name}, 
    #         []
    #         ):
    #     result['err_code'] = 2
    #     result['msg'] = '部门已存在'
    #     return result

    # 生成新增数据
    insert_data = {
        Department.ID: department_id,
        Department.COMPANY_ID: company_id,
        Department.NAME: name,
        Department.CREATE_TIME: datetime.utcnow(),
        Department.UPDATE_TIME: datetime.utcnow()
    }
    if superior:
        insert_data[Department.LEVEL] = superior[Department.LEVEL] + 1
    else:
        insert_data[Department.LEVEL] = 0

    Department.p_col.insert_one(insert_data)

    # 添加到组织架构
    update_result = logic_add_dept_to_org(company_id, department_id, superior_id)
    if update_result['err_code'] == 1:
        result['err_code'] = 3
        result['msg'] = '操作失败-部门已存在'
        return result
    elif update_result['err_code'] == 2:
        result['err_code'] = 3
        result['msg'] = '操作失败-部门已存在'
        return result
    elif update_result['err_code'] == 3:
        result['err_code'] = 4
        result['msg'] = update_result['msg']
        return result
    elif update_result['err_code'] != 0:
        result['err_code'] = 3
        result['msg'] = update_result['msg']
        return result


    result['doc_id'] = department_id
    return result

def clean_department(company_id):
    """清空部门结构"""
    org = Organization.p_col.find_one({Organization.ID: company_id})
    if org:
        try:
            Backup.p_col.insert_one(
                    {
                        Backup.CREATE_TIME: datetime.utcnow(),
                        Backup.UPDATE_TIME: datetime.utcnow(),
                        Backup.KEY: company_id,
                        Backup.VALUE: org,
                        }
                )
        except:
            return False, '更新组织架构备份失败'

    Organization.p_col.delete_one({Organization.ID: company_id})

    departments = list(Department.s_col.find({Department.COMPANY_ID: company_id}))
    try:
        Backup.p_col.insert_one(
                {
                    Backup.CREATE_TIME: datetime.utcnow(),
                    Backup.UPDATE_TIME: datetime.utcnow(),
                    Backup.KEY: company_id,
                    Backup.VALUE: departments,
                    }
                )
    except:
        return False, '更新部门备份失败'
    Department.p_col.delete_many({Department.COMPANY_ID: company_id})

    # 初始化组织架构
    org_data = Organization.gen_default_organization(company_id)
    Organization.p_col.insert_one(org_data)

    return True, ''


def refresh_department(company_id, department_data, user_data):
    """重刷部门组织结构"""
    company = Company.s_col.find_one(company_id)
    if not company:
        return False, '公司id异常'
    ok, msg = clean_department(company_id)
    if not ok:
        return False, msg

    # 创建部门
    department_dict = dict()
    for department_id, department_name, super_department_id in department_data:
        department_dict.setdefault(str(department_id), {'name': department_name})
        department_dict[str(department_id)]['super_id'] = super_department_id

    exist_department = {'top'}
    while len(department_dict) >= len(exist_department):
        for i in department_dict:
            if i in exist_department:
                continue
            if department_dict[i]['super_id'] in exist_department:
                super_id = department_dict[i]['super_id']
                if super_id == 'top':
                    super_id = None
                logic_create_department(
                        company_id, 
                        department_dict[i]['name'], 
                        super_id, 
                        i
                        )
                exist_department.add(i)
                break

    # 刷新员工信息
    # 获取默认角色
    role = Role.s_col.find_one(
            {Role.COMPANY_ID: company_id, Role.TYPE: Role.Type.NORMAL},
            [Role.ID]
            )
    if not role:
        return False, '默认角色异常'
    phone_set = set(user_data.keys())
    user_map = dict()
    # 获取本地员工信息
    for company_user in CompanyUser.s_col.find({CompanyUser.COMPANY_ID: company_id}):
        user_map[company_user[CompanyUser.PHONE]] = company_user
    
    for phone in phone_set:
        indi_user = IndividualUser.s_col.find_one(
               {IndividualUser.PHONE: phone}, [IndividualUser.ID]
               )
        if not indi_user:
            # 创建用户
            ok, indi_user_id = logic_create_indi_user(phone, user_data[phone]['name'], user_data[phone]['password'])
            if not ok:
                return False, '创建用户失败'
        else:
            indi_user_id = indi_user[IndividualUser.ID]

        department_ids = list()
        for i in user_data[phone]['department']:
            if i in department_dict:
                department_ids.append(i)
                
        if phone not in user_map:
            # 创建员工
            # 创建平台员工
            resp = PaasApi.create_company_user(
                    company[Company.SECRET_ID], 
                    company[Company.SECRET_KEY], 
                    phone, user_data[phone]['name'], 
                    company[Company.DEFAULT_ROLE_ID], 
                    company[Company.DEFAULT_DEPARTMENT_ID], 
                    company[Company.DEFAULT_PRODUCTS], 
                    )
            user_id = resp['data']['_id']
            secret_id = resp['data']['app_id']
            secret_key = resp['data']['sign_key']
            # 创建本地员工
            ok, msg = logic_create_company_user(
                    company_id, indi_user_id, role[Role.ID], user_data[phone]['name'],
                    phone, user_id, None, secret_id, secret_key, department_ids)
            if not ok:
                return False, msg
        else:
            # 更新员工信息
            try:
                err_code = logic_update_user_superiors(
                        company_id, user_map[phone][CompanyUser.ID], None)
                if err_code != 0:
                    return False, '更新user_tree失败'
            except Exception as e:
                print(e)
                return False, '更新user_tree异常'

            # 更新部门信息
            CompanyUser.p_col.update_one(
                    {CompanyUser.ID: user_map[phone][CompanyUser.ID]},
                    {'$set': {
                        CompanyUser.DEPARTMENT_IDS: department_ids,
                        CompanyUser.UPDATE_TIME: datetime.utcnow(),
                        }
                     }
                    )

    # 更新原员工信息
    for phone in user_map:
        if phone not in phone_set:
            try:
                err_code = logic_update_user_superiors(
                        company_id, user_map[phone][CompanyUser.ID], None)
                if err_code != 0:
                    return False, '更新user_tree失败'
            except Exception as e:
                print(e)
                return False, '更新user_tree异常'

    return True, None


def update_or_create_user(company_id, phone, name, password, department_ids, role_id, status, new_phone):
    """更新用户信息"""
    company = Company.s_col.find_one(company_id)
    if not company:
        return False, '公司id异常'
    if status:
        if status not in [CompanyUser.Status.NORMAL, CompanyUser.Status.FORBIDDEN]:
            return False, '员工状态异常'
    if role_id:
        role = Role.s_col.find_one(role_id)
        if not role:
            return False, '角色异常'

    indi_user = IndividualUser.p_col.find_one(
           {IndividualUser.PHONE: phone}, [IndividualUser.ID, IndividualUser.SECRET_KEY]
           )
    if not indi_user:
        # 创建用户
        if not name:
            return False, '创建用户缺失用户名'
        ok, indi_user_id = logic_create_indi_user(phone, name, password)
        if not ok:
            return False, '创建用户失败'

        indi_user = IndividualUser.p_col.find_one(
                {IndividualUser.PHONE: phone}, [IndividualUser.ID, IndividualUser.SECRET_KEY]
                )
    else:
        indi_user_id = indi_user[IndividualUser.ID]

    result = {'user_id': indi_user_id}
    checked_department_ids = list()
    if department_ids:
        for i in department_ids.split(','):
            if Department.s_col.find_one(i, []):
                checked_department_ids.append(i)

    company_user = CompanyUser.p_col.find_one({CompanyUser.COMPANY_ID: company_id, CompanyUser.PHONE: phone})
    if not company_user:
        # 创建员工
        # 创建平台员工
        if not name:
            return False, '创建用户缺失用户名'
        if not role_id:
            return False, '创建用户缺失角色'
        resp = PaasApi.create_company_user(
                company[Company.SECRET_ID], 
                company[Company.SECRET_KEY], 
                phone, name, 
                company[Company.DEFAULT_ROLE_ID], 
                company[Company.DEFAULT_DEPARTMENT_ID], 
                company[Company.DEFAULT_PRODUCTS], 
                )
        try: 
            user_id = resp['data']['_id']
            secret_id = resp['data']['app_id']
            secret_key = resp['data']['sign_key']
            # 创建本地员工
            ok, msg = logic_create_company_user(
                    company_id, indi_user_id, role_id, name,
                    phone, user_id, None, secret_id, secret_key, checked_department_ids)
            if not ok:
                return False, msg
        except:
            return False, '平台创建员工报错'

    company_user = CompanyUser.p_col.find_one({CompanyUser.COMPANY_ID: company_id, CompanyUser.PHONE: phone})
    if not company_user:
        return False, '创建员工失败'
    # 更新员工信息
    update_data = dict()
    if checked_department_ids:
        update_data[CompanyUser.DEPARTMENT_IDS] = checked_department_ids

    if role_id:
        update_data[CompanyUser.ROLE_ID] = role_id

    if status:
        update_data[CompanyUser.STATUS] = status

    if name:
        # 更新init用户信息
        try:
            IndividualUser.p_col.update_one(
                    {IndividualUser.PHONE: phone}, 
                    {'$set': {
                        IndividualUser.NAME: name,
                        IndividualUser.UPDATE_TIME: datetime.utcnow(),
                        }
                     }
                    )
        except:
            return False, '修改账号手机号失败'

        update_data[CompanyUser.NAME] = name
        # 修改拼音
        # 防止生成的拼音数据过多
        gen_pinyin_name = str(name)
        if len(gen_pinyin_name) > 10:
            filter_digist = str.maketrans('', '', string.digits)
            if len(str(name).translate(filter_digist)) > 0:
                gen_pinyin_name = str(name).translate(filter_digist)
                gen_pinyin_name = gen_pinyin_name[:10]
        update_data[CompanyUser.PINYIN] = get_chinese_name_pinyin(gen_pinyin_name)

    if update_data:
        update_data[CompanyUser.UPDATE_TIME] = datetime.utcnow()

        CompanyUser.p_col.update_one(
                {CompanyUser.ID: company_user[CompanyUser.ID]},
                {'$set': update_data}
                )

    # 更新手机号
    if new_phone:
        try:
            IndividualUser.p_col.update_one(
                    {IndividualUser.PHONE: phone}, 
                    {'$set': {
                        IndividualUser.PHONE: new_phone,
                        IndividualUser.UPDATE_TIME: datetime.utcnow(),
                        }
                     }
                    )
        except:
            return False, '修改账号手机号失败'

        try: 
            CompanyUser.p_col.update_many(
                    {CompanyUser.PHONE: phone}, 
                    {'$set': {
                        CompanyUser.PHONE: new_phone,
                        CompanyUser.UPDATE_TIME: datetime.utcnow(),
                        }
                     }
                    )
        except:
            return False, '修改员工手机号失败'
        phone = new_phone

    company_user = CompanyUser.p_col.find_one({CompanyUser.COMPANY_ID: company_id, CompanyUser.PHONE: phone})
    if not company_user:
        return False, '创建员工失败'
    result ['name'] = company_user[CompanyUser.NAME]
    result ['status'] = company_user[CompanyUser.STATUS]
    result['secret_key'] = indi_user[IndividualUser.SECRET_KEY]
    return True, result

def refresh_user(company_id, user_data):
    """重刷员工结构"""
    company = Company.s_col.find_one(company_id)
    if not company:
        return False, '公司id异常'

    # 刷新员工信息
    # 获取默认角色
    role = Role.s_col.find_one(
            {Role.COMPANY_ID: company_id, Role.TYPE: Role.Type.NORMAL},
            [Role.ID]
            )
    if not role:
        return False, '默认角色异常'
    phone_set = set(user_data.keys())
    user_map = dict()
    # 获取本地员工信息
    for company_user in CompanyUser.s_col.find({CompanyUser.COMPANY_ID: company_id}):
        user_map[company_user[CompanyUser.PHONE]] = company_user
    
    for phone in phone_set:
        indi_user = IndividualUser.s_col.find_one(
               {IndividualUser.PHONE: phone}, [IndividualUser.ID]
               )
        if not indi_user:
            # 创建用户
            ok, indi_user_id = logic_create_indi_user(phone, user_data[phone]['name'], user_data[phone]['password'])
            if not ok:
                return False, '创建用户失败'
        else:
            indi_user_id = indi_user[IndividualUser.ID]

        department_ids = list()
        for i in user_data[phone]['department']:
            if Department.s_col.find_one(i, []):
                department_ids.append(i)
                
        if phone not in user_map:
            # 创建员工
            # 创建平台员工
            resp = PaasApi.create_company_user(
                    company[Company.SECRET_ID], 
                    company[Company.SECRET_KEY], 
                    phone, user_data[phone]['name'], 
                    company[Company.DEFAULT_ROLE_ID], 
                    company[Company.DEFAULT_DEPARTMENT_ID], 
                    company[Company.DEFAULT_PRODUCTS], 
                    )
            user_id = resp['data']['_id']
            secret_id = resp['data']['app_id']
            secret_key = resp['data']['sign_key']
            # 创建本地员工
            ok, msg = logic_create_company_user(
                    company_id, indi_user_id, role[Role.ID], user_data[phone]['name'],
                    phone, user_id, None, secret_id, secret_key, department_ids)
            if not ok:
                return False, msg
        else:
            # 更新员工信息
            try:
                err_code = logic_update_user_superiors(
                        company_id, user_map[phone][CompanyUser.ID], None)
                if err_code != 0:
                    return False, '更新user_tree失败'
            except Exception as e:
                print(e)
                return False, '更新user_tree异常'

            # 更新部门信息
            CompanyUser.p_col.update_one(
                    {CompanyUser.ID: user_map[phone][CompanyUser.ID]},
                    {'$set': {
                        CompanyUser.DEPARTMENT_IDS: department_ids,
                        CompanyUser.UPDATE_TIME: datetime.utcnow(),
                        }
                     }
                    )

    # 更新原员工信息
    for phone in user_map:
        if phone not in phone_set:
            try:
                err_code = logic_update_user_superiors(
                        company_id, user_map[phone][CompanyUser.ID], None)
                if err_code != 0:
                    return False, '更新user_tree失败'
            except Exception as e:
                print(e)
                return False, '更新user_tree异常'

    return True, None


def logic_update_department_data(department_data):
    """更新组织架构数据"""
    pass
