"""用户账号逻辑"""
from datetime import datetime

from bson import ObjectId

from ..model.individual_user import IndividualUser
from ..utils.common import md5_encrypt

def logic_create_indi_user(phone, name, password):
    """
    创建个人用户
    :param phone:
    :param name:
    :return indi_user_id:
    """

    try:
        insert_data = {
            IndividualUser.ID: str(ObjectId()),
            IndividualUser.NAME: name,
            IndividualUser.PHONE: phone,
            IndividualUser.GENDER: IndividualUser.GenderType.UNKNOWN,
            IndividualUser.SECRET_KEY: md5_encrypt(md5_encrypt(password)),
            IndividualUser.AVATAR_URL: '',
            IndividualUser.CREATE_TIME: datetime.utcnow(),
            IndividualUser.UPDATE_TIME: datetime.utcnow()
        }
        indi_user_id = IndividualUser.p_col.insert_one(insert_data).inserted_id
        return True, indi_user_id
    except Exception as e:
        return False, str(e) 
