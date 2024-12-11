import sys
from typing import Type, Any, Union

from app.models.Role import RoleEnum

print(sys.version)


def get_role_from_value(role_value: int) -> Union[RoleEnum, None]:
    """
    根据传入的role_value返回对应的RoleEnum枚举项。

    :param role_value: 角色的整数值，应该为 RoleEnum 中的值
    :return: 返回 RoleEnum 对象，如果找不到对应的枚举项则返回 None
    """
    try:
        # 通过值获取枚举项
        return RoleEnum(role_value)
    except ValueError:
        # 如果整数值没有对应的枚举项，返回 None 或者可以自定义错误处理
        return None


print(RoleEnum['VIP_4_0_CHANNEL'].value)