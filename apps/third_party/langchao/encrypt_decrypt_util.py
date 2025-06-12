"""
国密算法工具
"""
import base64
import json
import random
import string
from typing import Dict

from gmssl import func, sm2, sm3, sm4
from gmssl.sm2 import default_ecc_table

from ...configs.third_party_config import langchao_config


class EncryptDecryptUtil:
    """
    国密算法工具类
    """
    USER_ID = "xmsme"
    # 本地sm2公钥，由天元征信提供或自行生成
    LOCAL_PUBLIC_KEY = langchao_config['local_public_key']
    # 本地sm2私钥，由天元征信提供或自行生成
    LOCAL_PRIVATE_KEY =  langchao_config['local_private_key']
    # 天元征信sm2公钥
    REMOTE_PUBLIC_KEY = langchao_config['remote_public_key']
    # SM4 CBC模式的IV
    SM4_CBC_IV = "UI8wC9fW6cFh9SOS"

    @staticmethod
    def generate_encrypt_request(request_data: str) -> Dict[str, str]:
        """生成加密请求"""
        # 计算摘要
        summary = EncryptDecryptUtil.summary(request_data)
        # SM2签名
        sign = EncryptDecryptUtil.sign(summary, EncryptDecryptUtil.LOCAL_PRIVATE_KEY)

        # 生成随机SM4密钥
        random_sm4_key = EncryptDecryptUtil.generate_random_string()

        # SM4加密数据
        sm4_crypt = sm4.CryptSM4()
        sm4_crypt.set_key(random_sm4_key.encode("utf-8"), sm4.SM4_ENCRYPT)
        encrypt_data = sm4_crypt.crypt_cbc(
            EncryptDecryptUtil.SM4_CBC_IV.encode("utf-8"), request_data.encode("gbk")
        )
        encrypt_data = base64.b64encode(encrypt_data).decode("utf-8")

        # SM2加密SM4密钥
        sm2_crypt = sm2.CryptSM2(
            public_key=EncryptDecryptUtil.REMOTE_PUBLIC_KEY,
            private_key=EncryptDecryptUtil.LOCAL_PRIVATE_KEY,
            asn1=True,
        )
        key = sm2_crypt.encrypt(random_sm4_key.encode("utf-8"))
        # 对加密结果增加字节头 b'\x04', 兼容java加密
        key = b"\x04" + key
        key = key.hex().upper()

        return {
            "publicKey": EncryptDecryptUtil.LOCAL_PUBLIC_KEY,
            "key": key,
            "signatureData": sign,
            "requestData": encrypt_data,
        }

    @staticmethod
    def decrypt_data(response_data: str, sm4_key: str, sign: str) -> Dict:
        """解密数据"""
        # SM2解密SM4密钥
        sm2_crypt = sm2.CryptSM2(
            public_key=EncryptDecryptUtil.REMOTE_PUBLIC_KEY,
            private_key=EncryptDecryptUtil.LOCAL_PRIVATE_KEY,
            asn1=True,
        )
        sm4_key_bytes = bytes.fromhex(sm4_key)
        # 去掉第一个字节 b'\x04'
        sm4_key_bytes = sm4_key_bytes[1:]
        decrypt_sm4_key = sm2_crypt.decrypt(sm4_key_bytes)

        # SM4解密数据
        sm4_crypt = sm4.CryptSM4()
        sm4_crypt.set_key(decrypt_sm4_key, sm4.SM4_DECRYPT)
        decrypt_data = sm4_crypt.crypt_cbc(
            EncryptDecryptUtil.SM4_CBC_IV.encode(), base64.b64decode(response_data)
        )
        decrypt_data = decrypt_data.decode("utf-8")

        # 验证签名
        verified = EncryptDecryptUtil.verified_sign(
            decrypt_data, sign, EncryptDecryptUtil.REMOTE_PUBLIC_KEY
        )
        if not verified:
            print("验签失败，解密后结果与原文存在差别。")
            return None

        return json.loads(decrypt_data)

    @staticmethod
    def summary(msg: str) -> str:
        """计算SM3摘要"""
        s = sm3.sm3_hash(func.bytes_to_list(msg.encode("utf-8")))
        return s.upper()

    @staticmethod
    def sign(message: str, private_key: str) -> str:
        """SM2签名"""
            # 创建SM2实例
        sm2_crypt = sm2.CryptSM2(
            private_key=private_key,
            public_key=EncryptDecryptUtil.LOCAL_PUBLIC_KEY,
            asn1=True,
        )

        # 计算Z值
        z = EncryptDecryptUtil.sm2_get_z(
            EncryptDecryptUtil.USER_ID, EncryptDecryptUtil.LOCAL_PUBLIC_KEY[2:]
        )
        # 计算e值
        sm3_result = sm3.sm3_hash(func.bytes_to_list(bytes.fromhex(z + message)))

        # 生成随机数
        random_hex_str = func.random_hex(sm2_crypt.para_len)

        # 计算签名
        sign = sm2_crypt.sign(bytes.fromhex(sm3_result), random_hex_str)

        return sign.upper()

    @staticmethod
    def verified_sign(decrypt_data: str, sign: str, public_key: str) -> bool:
        """验证签名"""
        summary = EncryptDecryptUtil.summary(decrypt_data)

        # 计算Z值
        z = EncryptDecryptUtil.sm2_get_z(
            EncryptDecryptUtil.USER_ID, EncryptDecryptUtil.REMOTE_PUBLIC_KEY[2:]
        )
        # 计算e值
        e = sm3.sm3_hash(func.bytes_to_list(bytes.fromhex(z + summary)))

        sm2_crypt = sm2.CryptSM2(
            public_key=public_key,
            private_key=EncryptDecryptUtil.LOCAL_PRIVATE_KEY,
            asn1=True,
        )
        return sm2_crypt.verify(sign, bytes.fromhex(e))

    @staticmethod
    def generate_random_string() -> str:
        """
        生成16位随机字符串

        Returns:
            str: 16位随机字符串，只包含数字和字母

        Example:
            >>> generate_random_string()
            'a1b2c3d4e5f6g7h8'
        """
        # 生成包含数字和字母的字符集
        chars = string.ascii_letters + string.digits
        # 使用random.choices生成16位随机字符串
        return "".join(random.choices(chars, k=16))

    @staticmethod
    def sm2_get_z(user_id: str, public_key: str) -> str:
        """
        计算SM2签名中的Z值

        Args:
            user_id: 用户ID
            public_key: 公钥（十六进制字符串）

        Returns:
            str: Z值的十六进制字符串
        """
        # 计算用户ID的比特长度
        user_id_bits = len(user_id.encode("utf-8")) * 8

        # 构建待哈希的数据
        data = bytearray()
        # 添加用户ID长度（2字节）
        data.extend(user_id_bits.to_bytes(2, "big"))
        # 添加用户ID
        data.extend(user_id.encode("utf-8"))
        # 添加曲线参数a
        data.extend(bytes.fromhex(default_ecc_table["a"]))
        # 添加曲线参数b
        data.extend(bytes.fromhex(default_ecc_table["b"]))
        # 添加基点G
        data.extend(bytes.fromhex(default_ecc_table["g"]))
        # 添加公钥
        data.extend(bytes.fromhex(public_key))

        # 使用SM3计算哈希值
        z = sm3.sm3_hash(func.bytes_to_list(data))

        return z
