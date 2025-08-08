import base64
import ctypes

import requests

from .node import create_node_configs

node_configs = create_node_configs()

from .cluster import create_cluster_configs

cluster_configs = create_cluster_configs()


class ClusterConfigDecryptor:
    def __init__(self, so_path='./lib_decrypt.so'):
        # 加载共享库
        self.lib = ctypes.CDLL(so_path)

        # 定义函数原型
        self.lib.rsa_decrypt.argtypes = [
            ctypes.POINTER(ctypes.c_ubyte),  # 密文字节数组
            ctypes.c_int,  # 密文长度
            # ctypes.c_char_p                   # 私钥路径
        ]
        self.lib.rsa_decrypt.restype = ctypes.c_void_p

        self.lib.free_mem.argtypes = [ctypes.c_void_p]
        self.lib.free_mem.restype = None

    def decrypt(self, encrypted_data):
        """
        解密Base64编码的加密数据
        :param encrypted_data: Base64字符串
        :return: 解密后的明文
        """
        try:
            # Base64解码
            ciphertext = base64.b64decode(encrypted_data)

            # 转换为C类型
            buffer_type = (ctypes.c_ubyte * len(ciphertext))
            ciphertext_buffer = buffer_type(*ciphertext)

            # 调用C函数
            result_ptr = self.lib.rsa_decrypt(
                ciphertext_buffer,
                len(ciphertext),
                # private_key_path.encode('utf-8')
            )

            if not result_ptr:
                raise ValueError("Decryption failed")

            # 获取结果并释放内存
            result = ctypes.string_at(result_ptr)
            return result.decode('utf-8')
        finally:
            if result_ptr:
                self.lib.free_mem(result_ptr)


def deep_update_dict(original, update, decryptor: ClusterConfigDecryptor):
    """
    递归更新字典，深度合并
    :param original: 原始字典
    :param update: 要更新的字典
    :return: 更新后的字典
    """
    for key, value in update.items():
        if isinstance(value, dict):
            if (key in original and isinstance(original[key], dict)
                    and isinstance(value, dict)):
                deep_update_dict(original[key], value, decryptor)
        else:
            original[key] = decryptor.decrypt(value)
            print(f'成功加载 kms 配置: {key}')
    return original


kms = cluster_configs.get('kms', {})
if kms:
    print(f'开始加载 kms 配置')
    kms_host = kms['host']
    kms_group_id = kms['group_id']
    kms_app_id = kms['app_id']

    response = requests.get(f'{kms_host}/api/kms/get-data?group_id={kms_group_id}&app_id={kms_app_id}')

    # 检查请求是否成功（状态码 200 表示成功）
    if response.status_code == 200:
        print(f'成功获取 kms 配置')
        # 解析返回的 JSON 数据
        json_data = response.json()
        encrypted_config = json_data.get('data')

        so_path = 'libembedded_decrypt.so'
        decryptor = ClusterConfigDecryptor(so_path=so_path)
        deep_update_dict(cluster_configs, encrypted_config, decryptor)
    else:
        print('kms 配置加载失败，请检查！')
