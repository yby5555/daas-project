from copy import deepcopy
from datetime import datetime

from .base import Base
from queue import Queue

class Organization(Base):
    """
    公司组织结构

    * `_id` (str) - 同company_id

    * `user_hash_dict` (dict) - user_id到一个整数的映射，用来减少存储量
    * `department_hash_dict` (dict) - department_id到一个整数的映射
    * 被删除的用户和部门不会移除映射

    * `department_superior` (dict) - 部门的上级部门, key和value是每个部门的映射
    * `department_subordinate` (dict) - 部门的子部门列表, key是每个部门的映射,
    value是部门映射的列表, 本质为department_superior的冗余数据
    * `user_superior` (dict) - 每个人的上级列表, key和value是每个用户的映射
    * `user_subordinate` (dict) - 每个人的部下列表，key是每个用户的映射,
    value是用户映射的列表, 本质为user_superior的冗余数据

    * `user_version` (int) - 当前用户架构版本，用于作乐观锁使用, 每次更新锁值加一
    * `department_version` (int) - 当前部门架构版本，用于作乐观锁使用, 每次更新锁值加一
    * `weight` (dict) - key是department_id, value是int，默认为0

    """
    COL_NAME = 'organization'

    ROOT_DEPARTMENT = '-1'
    USER_HASH_DICT = 'user_hash_dict'
    DEPARTMENT_HASH_DICT = 'department_hash_dict'
    USER_SUPERIOR = 'user_superior'
    USER_SUBORDINATE = 'user_subordinate'
    WEIGHT = 'weight'
    DEPARTMENT_SUPERIOR = 'department_superior'
    DEPARTMENT_SUBORDINATE = 'department_subordinate'
    USER_VERSION = 'user_version'
    DEPARTMENT_VERSION = 'department_version'

    @classmethod
    def gen_default_organization(cls, company_id):
        """构建初始组织"""
        obj = {
            cls.ID: company_id,
            cls.USER_HASH_DICT: dict(),
            cls.USER_SUPERIOR: dict(),
            cls.USER_SUBORDINATE: dict(),
            cls.USER_VERSION: 0,
            cls.DEPARTMENT_HASH_DICT: {'': cls.ROOT_DEPARTMENT},
            cls.DEPARTMENT_SUPERIOR: dict(),
            cls.DEPARTMENT_SUBORDINATE: dict(),
            cls.DEPARTMENT_VERSION: 0,
            cls.UPDATE_TIME: datetime.utcnow(),
        }
        return obj

    @classmethod
    def get_user_subordinate_ids(cls, company_id, user_id):
        """
        获取一个用户的下属用户列表
        :param company_id:
        :param user_id:
        :return:
        """
        organization = cls.s_col.find_one(
                {cls.ID: company_id}, 
                [cls.USER_HASH_DICT, '%s.%s' % (cls.USER_SUBORDINATE, user_id)]
                )
        if not organization:
            return list()
        if user_id not in organization[cls.USER_HASH_DICT]:
            return list()
        user_hash_dict = organization[cls.USER_HASH_DICT]
        user_id = user_hash_dict[user_id]
        if user_id not in organization[cls.USER_SUBORDINATE]:
            return list()
        user_subordinate = organization[cls.USER_SUBORDINATE][user_id]

        user_hash_dict_reverse = {
            user_hash_dict[_]: _ for _ in user_hash_dict
        }
        result = list()
        for _id in user_subordinate:
            if _id not in user_hash_dict_reverse:
                continue
            result.append(user_hash_dict_reverse[_id])
        return result

    @classmethod
    def get_company_subordinate_user_id_dict(cls, company_id):
        """
        获取一个公司的所有用户的下属列表字典
        :param company_id:
        :return:
        .e.g:
        {
            'user_id1': ['user_id2', 'user_id3'],
            'user_id2': [],
            'user_id3': ['user_id2'],
        }
        """
        organization = cls.s_col.find_one(
            {cls.ID: company_id}, [ cls.USER_HASH_DICT, cls.USER_SUBORDINATE]
        )
        if not organization:
            return dict()
        user_hash_dict = organization[cls.USER_HASH_DICT]
        user_hash_dict_reverse = {user_hash_dict[_]: _ for _ in user_hash_dict}
        user_subordinates = organization[cls.USER_SUBORDINATE]

        result = dict()
        for user_id in user_subordinates:
            user_id_rev = user_hash_dict_reverse[user_id]
            result[user_id_rev] = list()
            for subordinate_id in user_subordinates[user_id]:
                result[user_id_rev].append(
                    user_hash_dict_reverse[subordinate_id])

        return result

    @classmethod
    def get_user_superior_ids(cls, company_id, user_id):
        """
        获取一个用户的主管列表
        :param company_id:
        :param user_id:
        :return:
        """
        organization = cls.s_col.find_one(
                {cls.ID: company_id}, 
                [cls.USER_HASH_DICT, '%s.%s' % (cls.USER_SUPERIOR, user_id)]
                )
        if not organization:
            return list()
        if user_id not in organization[cls.USER_HASH_DICT]:
            return list()
        user_hash_dict = organization[cls.USER_HASH_DICT]
        user_id = user_hash_dict[user_id]
        user_superior = organization[cls.USER_SUPERIOR][user_id]
        if user_id not in organization[cls.USER_SUPERIOR]:
            return list()

        user_hash_dict_reverse = {user_hash_dict[_]: _ for _ in user_hash_dict}
        result = list()
        for _id in user_superior:
            if _id not in user_hash_dict_reverse:
                continue
            result.append(user_hash_dict_reverse[_id])
        return result

    @classmethod
    def get_company_superior_user_id_dict(cls, company_id):
        """
        获取一个公司的所有用户的上司列表字典
        :param company_id:
        :return:
        .e.g:
        {
            'user_id1': ['user_id2', 'user_id3'],
            'user_id2': [],
            'user_id3': ['user_id2'],
        }
        """
        organization = cls.s_col.find_one(
            {cls.ID: company_id}, [ cls.USER_HASH_DICT, cls.USER_SUPERIOR]
        )
        if not organization:
            return dict()

        user_hash_dict = organization[cls.USER_HASH_DICT]
        user_hash_dict_reverse = {
            user_hash_dict[_]: _ for _ in user_hash_dict
        }
        user_superior = organization[cls.USER_SUPERIOR]

        result = dict()
        for user_id in user_superior:
            user_id_rev = user_hash_dict_reverse[user_id]
            result[user_id_rev] = list()
            for superior_id in user_superior[user_id]:
                result[user_id_rev].append(
                    user_hash_dict_reverse[superior_id])

        return result

    @classmethod
    def get_department_superior_dict(cls, company_id):
        """
        获取一个公司的部门的上级部门字典
        :param company_id:
        :return:
        """
        org = cls.s_col.find_one(
                {cls.ID: company_id},
                [cls.DEPARTMENT_HASH_DICT, cls.DEPARTMENT_SUPERIOR]
        )
        if not org:
            return dict()
        hash_dict = org[cls.DEPARTMENT_HASH_DICT]
        hash_dict_rev = {hash_dict[_]: _ for _ in hash_dict}
        hash_dict_rev[cls.ROOT_DEPARTMENT] = ''
        result = dict()
        department_superior = org[cls.DEPARTMENT_SUPERIOR]
        for department_id in department_superior:
            sup_id = hash_dict_rev[department_superior[department_id]]
            department_id = hash_dict_rev[department_id]
            result[department_id] = sup_id
        return result

    @classmethod
    def get_same_level_department_ids(cls, company_id, superior_id):
        """
        获取一个部门的同级部门
        :param company_id:
        :param superior_id:
        :return:
        """
        if not superior_id:
            superior_id = ''
        superior_dict = cls.get_department_superior_dict(company_id)
        result = list()
        for dep_id in superior_dict:
            if superior_dict[dep_id] == superior_id:
                result.append(dep_id)
        return result

    @classmethod
    def get_department_tree(cls, company_id):
        """
        建立部门树
        :param company_id:
        :return:
        [
            {
                '_id': 'id1',
                'department_tree': [
                    {
                        '_id': 'id2',
                        'department_tree': []
                    }
                ]
            }
        ]
        """
        org = cls.s_col.find_one(
            {cls.ID: company_id},
            [
                cls.DEPARTMENT_HASH_DICT,
                cls.DEPARTMENT_SUPERIOR,
                cls.WEIGHT,
            ]
        )
        if not org:
            return list()
        hash_dict = org[cls.DEPARTMENT_HASH_DICT]
        hash_dict_rev = {
            hash_dict[_]: _ for _ in hash_dict
        }
        hash_dict_rev[cls.ROOT_DEPARTMENT] = ''
        superior_dict = org[Organization.DEPARTMENT_SUPERIOR]

        in_dict = dict()
        for department_id in superior_dict:
            if superior_dict[department_id] == cls.ROOT_DEPARTMENT:
                continue
            superior_id = superior_dict[department_id]
            in_dict.setdefault(superior_id, 0)
            in_dict[superior_id] += 1

        node_dict = dict()
        result = list()

        queue = Queue()
        for department_id in superior_dict:
            node_dict[department_id] = {
                '_id': hash_dict_rev[department_id],
                'department_tree': list()
            }
            if in_dict.get(department_id, 0) == 0:
                queue.put(department_id)

        while not queue.empty():
            department_id = queue.get()
            node_dict[department_id]['department_tree'] = sorted(
                node_dict[department_id]['department_tree'],
                key=lambda x: (org.get(cls.WEIGHT, dict()).get(x['_id'], 99999), x['_id']))
            if superior_dict[department_id] != cls.ROOT_DEPARTMENT:
                superior_id = superior_dict[department_id]
                in_dict[superior_id] -= 1
                node_dict[superior_id]['department_tree'].append(
                    node_dict[department_id])
                if not in_dict[superior_id]:
                    queue.put(superior_id)
            else:
                result.append(node_dict[department_id])

        # 将所有部门按照创建时间排序
        result = sorted(result, key=lambda x: (org.get(cls.WEIGHT, dict()).get(x['_id'], 99999), x['_id']))

        return result

    @classmethod
    def get_department_tree_for_lead_engine(cls, company_id):
        """
        建立部门树(线索引擎要求格式)
        :param company_id:
        :return:
        [
            {
                'id': 'id1',
                'subMember': [
                    {
                        'id': 'id2',
                        'subMember': []
                    }
                ]
            }
        ]
        """
        org = cls.s_col.find_one(
            {cls.ID: company_id},
            [
                cls.DEPARTMENT_HASH_DICT,
                cls.DEPARTMENT_SUPERIOR,
                cls.WEIGHT,
            ]
        )
        if not org:
            return list()
        hash_dict = org[cls.DEPARTMENT_HASH_DICT]
        hash_dict_rev = {
            hash_dict[_]: _ for _ in hash_dict
        }
        hash_dict_rev[cls.ROOT_DEPARTMENT] = ''
        superior_dict = org[Organization.DEPARTMENT_SUPERIOR]

        in_dict = dict()
        for department_id in superior_dict:
            if superior_dict[department_id] == cls.ROOT_DEPARTMENT:
                continue
            superior_id = superior_dict[department_id]
            in_dict.setdefault(superior_id, 0)
            in_dict[superior_id] += 1

        node_dict = dict()
        result = list()

        queue = Queue()
        for department_id in superior_dict:
            node_dict[department_id] = {
                'id': hash_dict_rev[department_id],
                'subMember': list()
            }
            if in_dict.get(department_id, 0) == 0:
                queue.put(department_id)

        while not queue.empty():
            department_id = queue.get()
            node_dict[department_id]['subMember'] = sorted(
                node_dict[department_id]['subMember'],
                key=lambda x: (org.get(cls.WEIGHT, dict()).get(x['id'], 99999), x['id']))
            if superior_dict[department_id] != cls.ROOT_DEPARTMENT:
                superior_id = superior_dict[department_id]
                in_dict[superior_id] -= 1
                node_dict[superior_id]['subMember'].append(
                    node_dict[department_id])
                if not in_dict[superior_id]:
                    queue.put(superior_id)
            else:
                result.append(node_dict[department_id])

        # 将所有部门按照创建时间排序
        result = sorted(result, key=lambda x: (org.get(cls.WEIGHT, dict()).get(x['id'], 99999), x['id']))

        return result

    @classmethod
    def get_department_subordinate_ids(cls, company_id, department_ids):
        """
        获取部门列表的下属部门
        :param company_id:
        :param department_ids:, 为None的时候返回全部
        :return:
        """
        org = cls.s_col.find_one(
            {cls.ID: company_id}, [cls.DEPARTMENT_HASH_DICT, cls.DEPARTMENT_SUBORDINATE]
        )
        if not org:
            return list()
        department_ids = deepcopy(department_ids)
        result = set()
        hash_dict = org[cls.DEPARTMENT_HASH_DICT]

        if department_ids is None:
            department_ids = list(hash_dict.keys())
        department_ids = list(filter(
            lambda x: x in hash_dict, department_ids,
        ))
        for index in range(len(department_ids)):
            department_ids[index] = hash_dict[department_ids[index]]

        hash_dict_rev = {
            hash_dict[_]: _ for _ in hash_dict
        }

        for department_id in org[Organization.DEPARTMENT_SUBORDINATE]:
            if department_id not in department_ids:
                continue
            result.update(
                org[Organization.DEPARTMENT_SUBORDINATE][department_id])

        result_rev = list()
        for _id in result:
            result_rev.append(hash_dict_rev[_id])

        return result_rev


    @classmethod
    def get_department_subordinate_ids_dict(cls, company_id, key_department_ids_dict):
        """
        获取字典中值(部门列表)的下属部门
        :param company_id:
        :param key_department_ids_dict: <key, 部门列表>
        :return:
        """
        org = cls.s_col.find_one(
            {cls.ID: company_id}, [cls.DEPARTMENT_HASH_DICT, cls.DEPARTMENT_SUBORDINATE]
        )
        if not org:
            return key_department_ids_dict
        for key, original_department_ids in key_department_ids_dict.items():
            department_ids = deepcopy(original_department_ids)
            result = set()
            hash_dict = org[cls.DEPARTMENT_HASH_DICT]

            if department_ids is None:
                department_ids = list(hash_dict.keys())
            department_ids = list(filter(
                lambda x: x in hash_dict, department_ids,
            ))
            for index in range(len(department_ids)):
                department_ids[index] = hash_dict[department_ids[index]]

            hash_dict_rev = {
                hash_dict[_]: _ for _ in hash_dict
            }

            for department_id in org[Organization.DEPARTMENT_SUBORDINATE]:
                if department_id not in department_ids:
                    continue
                result.update(
                    org[Organization.DEPARTMENT_SUBORDINATE][department_id])

            result_rev = list()
            for _id in result:
                result_rev.append(hash_dict_rev[_id])
            result_rev += original_department_ids
            all_has_permission_department_ids_set = set(result_rev)
            key_department_ids_dict[key] = list(all_has_permission_department_ids_set)

        return key_department_ids_dict


    @classmethod
    def get_users_subordinate_map(cls, company_id, user_ids):
        """
        获取多个用户的下属用户列表
        :param company_id:
        :param user_ids:
        :return: dict=（uid1=list1, uid2=list2）
        """
        organization = cls.s_col.find_one(
            {cls.ID: company_id}, [cls.USER_HASH_DICT, cls.USER_SUBORDINATE]
        )
        if not organization:
            return dict()
        # 获取在列表里面的数据
        user_hash_dict = organization[cls.USER_HASH_DICT]
        in_dict_uids = [_uid for _uid in user_ids if _uid in user_hash_dict]
        if not in_dict_uids:
            return dict()
        uid_seq_list = [user_hash_dict[_v] for _v in in_dict_uids if user_hash_dict.get(_v)]
        f_user_subordinate = organization[cls.USER_SUBORDINATE]
        user_hash_dict_reverse = {
            user_hash_dict[_]: _ for _ in user_hash_dict
        }
        result_map = dict()
        for _seq_no in uid_seq_list:
            if not all((
                (user_hash_dict_reverse.get(_seq_no)),
                (f_user_subordinate.get(_seq_no))
            )):
                continue
            _uid = user_hash_dict_reverse.get(_seq_no)
            result_map[_uid] = [user_hash_dict_reverse.get(_v) for _v
                                in f_user_subordinate.get(_seq_no) if user_hash_dict_reverse.get(_v)]
        return result_map

    @classmethod
    def get_weight(cls, company_id):
        data = cls.s_col.find_one({cls.ID: company_id}, [cls.WEIGHT])
        return data or dict()

    @classmethod
    def update_weight(cls, company_id, weight):
        Organization.p_col.update_one({"_id": company_id}, {"$set": {cls.WEIGHT: weight}})
        return True
