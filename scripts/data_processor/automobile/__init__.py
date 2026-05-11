import time

from apps.utils.id_helper import la_id_to_name_id, name_id_to_la_id
from scripts.yby_test import new_test_post

endpoint = 'automobile/automobile_api/manufacturer/search'

params = {
    'pageIndex': 3,
    'pageSize': 10,
}

new_test_post(endpoint, params)


from scripts.yby_test import new_test_get

endpoint = 'automobile/automobile_api/manufacturer/details'

params = {
    'manufacturerId': 'd3d5772e4c726526',
    'province':'甘肃'
}


new_test_get(endpoint, params)
print(la_id_to_name_id('fb7729da937dad47'))
print(name_id_to_la_id('09V3LkxyZSY='))

endpoint = 'automobile/automobile_api/manufacturer/intra_brand_sales_ranking'
params = {
    'manufacturerId': 'd3d5772e4c726526',
    'carId':'3a9dac0300d27f01'
}
new_test_get(endpoint, params)



endpoint = 'automobile/automobile_api/manufacturer/national_sales_ranking'
params = {
    'manufacturerId': 'fb631cdc44b4cea7',
    'year':"2025",
    'month':"08"
}
new_test_get(endpoint, params)



from scripts.test_internal_api import test_get
endpoint = 'automobile/automobile_api/manufacturer/business_layout'

params = {
    'manufacturerId': 'fb7729da937dad47',
}
test_get(endpoint, params)


endpoint = 'automobile/automobile_api/manufacturer/business_district_traffic_ranking'

params = {
    'manufacturerId': 'd3d5772e4c726526',
}
test_get(endpoint, params)


endpoint = 'automobile/automobile_api/manufacturer/dealer_list'

params = {
    "manufacturerId": "d3d5772e4c726526",
    "pageIndex": "1",
    "pageSize": "20",
    "province": "福建省",
    "city": "泉州"
}
new_test_get(endpoint, params)


endpoint = 'automobile/automobile_api/manufacturer/car_trim_list'

params = {
    'manufacturerId': 'd3d5772e4c726526',
    'secondCarType':"小型SUV, 紧凑型SUV, 中型SUV",
    'pageIndex':1,
    'pageSize':5,
}
new_test_get(endpoint, params)


endpoint = 'automobile/automobile_api/manufacturer/national_sales_ranking'

params = {
    "manufacturerId": "c5aeccfcde379142",
    "carId": "9c2c584072ca4587"
}
new_test_get(endpoint, params)

endpoint = "automobile/automobile_api/manufacturer/on_sale_car_model_list"
params = {
    "manufacturerId": "227d029c5d636c6b",
    "pageIndex": "2",
    "pageSize": "10"
}
new_test_get(endpoint, params)

