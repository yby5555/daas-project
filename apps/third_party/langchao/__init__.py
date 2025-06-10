"""
浪潮卓数接口请求
"""

import base64
import hashlib
import hmac
import json
import time
import uuid
from datetime import datetime

import requests

from .encrypt_decrypt_util import EncryptDecryptUtil
from ...configs.third_party_config import langchao_config


class EncryptedRequest:
    """浪潮卓数请求"""

    url = "https://dataapi.ydt365.cn/fsp-gateway/getData"

    def __init__(self, app_id, app_key) -> None:
        self.app_id = app_id  # 需要联系工作人员线下提供
        self.app_key = app_key  # 需要联系工作人员线下提供

    @staticmethod
    def generate_sign(data: str, key: str) -> str:
        """生成HMAC-SHA256签名"""
        key_bytes = key.encode("utf-8")
        data_bytes = data.encode("utf-8")
        signature = hmac.new(key_bytes, data_bytes, hashlib.sha256).digest()
        return base64.b64encode(signature).decode("utf-8")

    @staticmethod
    def generate_random_string() -> str:
        """生成16位随机字符串"""
        return str(uuid.uuid4()).replace("-", "")[:16]

    def json_post(self, data: str) -> dict:
        """发送POST请求"""
        app_id = self.app_id
        timestamp = str(int(time.time() * 1000))
        nonce = self.generate_random_string()
        text_sign = app_id + timestamp + nonce
        sign = self.generate_sign(text_sign, self.app_key)
        service_version = "1.1.0"

        # 接口请求头
        headers = {
            "appId": app_id,
            "nonce": nonce,
            "timestamp": timestamp,
            "sign": sign,
            "serviceVersion": service_version,
        }
        headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

        response = requests.post(
            self.url,
            data=data,
            headers=headers,
            timeout=60,
        )
        return response.json()


def main():
    langchao_request = EncryptedRequest(langchao_config['app_id'], langchao_config['app_key'])

    service_id = "DSF.JINAN.TYDSJXYGLYXGS.TYZX.QYJBXX.1002"
    call_desc = ""

    # 业务参数
    business_params = {
        "companyName": "上海震曦汽配有限公司"
    }

    # 入参加密加签
    data_encrypt = EncryptDecryptUtil.generate_encrypt_request(
        json.dumps(business_params, separators=(",", ":"), ensure_ascii=False)
    )
    # 构建请求参数
    request_data = {
        "serviceId": service_id,
        "callDesc": call_desc,
        "encryptData": {
            "encryptedData": data_encrypt["requestData"],
            "key": data_encrypt["key"],
            "signatureData": data_encrypt["signatureData"],
        },
    }
    print(request_data)
    print(json.dumps(request_data, separators=(",", ":")))

    # 发送请求
    print("发送请求时间")
    print(datetime.now())
    response_data = langchao_request.json_post(json.dumps(request_data))

    # 处理响应
    print(response_data)
    print("收到结果时间")
    print(datetime.now())

    # 解密响应数据
    result = response_data.get("result", {})
    encrypted_result = result.get("encryptedData")
    sm4_key = result.get("key")
    signature_data = result.get("signatureData")

    # 解密和验证签名
    decrypted_result = EncryptDecryptUtil.decrypt_data(
        encrypted_result, sm4_key, signature_data
    )
    print("解密后的结果：")
    print(decrypted_result)


if __name__ == "__main__":
    main()
