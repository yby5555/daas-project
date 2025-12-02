
def clean_dict_data(dict_data):
    """
    清除字典中的空值：
    - 空 dict {}
    - 空 list []
    - 空字符串 "" 或特定字符串 ['null', 'Null', '无', 'None']
    """
    if not isinstance(dict_data, dict):
        return dict_data

    empty_values = {'null', 'Null', '无', 'None'}
    keys_to_delete = []

    for key, value in dict_data.items():
        if isinstance(value, dict) and not value:
            keys_to_delete.append(key)
        elif isinstance(value, list) and not value:
            keys_to_delete.append(key)
        elif isinstance(value, str) and (not value or value in empty_values):
            keys_to_delete.append(key)
        elif not value:
            keys_to_delete.append(key)

    for key in keys_to_delete:
        dict_data.pop(key, None)

    return dict_data


