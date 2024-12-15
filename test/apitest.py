from enum import Enum

class RoleEnum(Enum):
    ORDINARY_USER = 0
    VIP_4_0_CHANNEL = 1  # 付费4.0通道
    VIP_PPT_CHANNEL = 2  # 付费PPT通道

# 已知值
value = 1

# 通过值获取枚举项
try:
    role = RoleEnum(value)  # 枚举类的实例化
    print(role.name)  # 输出：VIP_4_0_CHANNEL
except ValueError:
    print("没有匹配的枚举值")

if __name__ == '__main__':
