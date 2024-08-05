"""demo接口"""
import random
from datetime import datetime
from bson import ObjectId

from ..model.demo import Demo

def get_demo_result(key):
    data = Demo.s_col.find_one({Demo.KEY: key})
    if not data:
        insert_data = {
            Demo.ID: str(ObjectId()),
            Demo.KEY: key,
            Demo.CREATE_TIME: datetime.utcnow(),
            Demo.UPDATE_TIME: datetime.utcnow(),
            Demo.STATUS: Demo.Status.ACTIVE,
            Demo.DESC: str(random.randint(0, 100000))
        }
        Demo.p_col.insert_one(insert_data)
        return insert_data[Demo.DESC]

    else:
        return data[Demo.DESC]
