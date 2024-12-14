from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS `cakey_vip` (
    `id` BIGINT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `password` VARCHAR(255) NOT NULL  COMMENT '密钥',
    `is_used` SMALLINT NOT NULL  COMMENT '默认为0-未使用，1-已使用' DEFAULT 0,
    `type` INT NOT NULL  COMMENT '哪一类型的VIP' DEFAULT 0,
    `days` INT NOT NULL  COMMENT 'VIP有效时长，单位：天' DEFAULT 0,
    `created_time` DATETIME(6) NOT NULL  COMMENT '卡密创建时间' DEFAULT CURRENT_TIMESTAMP(6),
    `used_time` DATETIME(6)   COMMENT '卡密使用时间'
) CHARACTER SET utf8mb4;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS `cakey_vip`;"""
