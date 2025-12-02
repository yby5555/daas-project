from binascii import a2b_hex
from hashlib import md5
import binascii
from base64 import decodebytes, encodebytes

def decode_base64_str(result):
    """ nameId ת enterpriseId """
    result = result.encode()
    if isinstance(result, (list, tuple)):
        return [binascii.b2a_hex(decodebytes(d)) for d in result]
    return binascii.b2a_hex(decodebytes(result)).decode()


def encode_base64_str(result):
    """ enterpriseId ת nameId """
    if isinstance(result, (list, tuple)):
        return [encodebytes(binascii.a2b_hex(d)).strip() for d in result]
    return encodebytes(binascii.a2b_hex(result)).strip().decode()


class MD5Exception(Exception):
    """"""
    pass


def str_32_md5(target):
    if target is None:
        raise MD5Exception()
    if isinstance(target, str):
        return md5(target.encode("utf-8")).hexdigest()
    if isinstance(target, int) or isinstance(target, float):
        return md5(str(target)).hexdigest()
    raise MD5Exception()


def str_md5(target, digit=32):
    if digit == 32:
        return str_32_md5(target)
    elif digit == 16:
        return str_32_md5(target)[8:-8]
    raise MD5Exception()


def str_md5_base64(target, digit=32):
    import base64

    value = str_md5(target, digit)
    a = a2b_hex(value)
    b = base64.b64encode(a)
    b = b.decode().rstrip("\n")
    return b

# print(str_md5_base64('https://www.chinanews.com/gn/2025/10-16/10499816.shtml',16))

