import base64
import json

EACH_ROUND_TAKE_LIMIT = 10 # 最多10个号同时闯关

ONE_DAY = 24 * 60 * 60

class PLAYER_STATUS:
    IDLE = 1
    BATTLING = 2
    BATTLE_FINISHED = 3
    DEAD = 4


def parse_jwt(token):
    """
    解析JWT令牌并返回其内容为JSON格式

    参数:
    token (str): JWT令牌字符串

    返回:
    dict: 包含header和payload的字典
    """
    # 分割令牌为三部分
    try:
        header_b64, payload_b64, signature = token.split('.')
    except ValueError:
        raise ValueError("无效的JWT格式，应该包含两个点分隔的三个部分")

    # 解码header (添加必要的填充)
    header_b64 += '=' * (4 - len(header_b64) % 4) if len(header_b64) % 4 else ''
    try:
        header_bytes = base64.urlsafe_b64decode(header_b64)
        header = json.loads(header_bytes)
    except Exception as e:
        raise ValueError(f"无法解码header: {str(e)}")

    # 解码payload (添加必要的填充)
    payload_b64 += '=' * (4 - len(payload_b64) % 4) if len(payload_b64) % 4 else ''
    try:
        payload_bytes = base64.urlsafe_b64decode(payload_b64)
        payload = json.loads(payload_bytes)
    except Exception as e:
        raise ValueError(f"无法解码payload: {str(e)}")

    # 不验证签名，因为这需要密钥

    # 整合结果并返回
    result = {
        "header": header,
        "payload": payload
    }

    return result