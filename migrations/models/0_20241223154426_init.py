from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS `user` (
    `user_id` CHAR(36) NOT NULL  PRIMARY KEY,
    `account` VARCHAR(100) NOT NULL  COMMENT '账户' DEFAULT '',
    `username` VARCHAR(100) NOT NULL  COMMENT '名称' DEFAULT '',
    `password` VARCHAR(100) NOT NULL  COMMENT '密码' DEFAULT '',
    `phone` VARCHAR(100) NOT NULL  COMMENT '电话号' DEFAULT '',
    `email` VARCHAR(100) NOT NULL  DEFAULT '',
    `gender` SMALLINT NOT NULL  COMMENT '0 为男，1 为女' DEFAULT 0,
    `points` BIGINT NOT NULL  COMMENT '积分' DEFAULT 0,
    `photo_url` VARCHAR(100) NOT NULL  COMMENT '头像的url(地址)' DEFAULT '',
    `invitation_code` VARCHAR(30) NOT NULL  COMMENT '邀请码',
    `identify` SMALLINT NOT NULL  COMMENT '0-普通用户，1-一级代理商，2-二级代理商，3-管理员' DEFAULT 0
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `userrole` (
    `id` BIGINT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `user_id` CHAR(36) NOT NULL,
    `role_id` INT NOT NULL  DEFAULT 0,
    `expire_time` DATETIME(6) NOT NULL  COMMENT '会员过期时间',
    KEY `idx_userrole_user_id_39ea6a` (`user_id`),
    KEY `idx_userrole_role_id_854f03` (`role_id`)
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `role` (
    `role_id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `value` INT NOT NULL
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `cakey` (
    `id` BIGINT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `password` VARCHAR(255) NOT NULL  COMMENT '密钥',
    `is_used` SMALLINT NOT NULL  COMMENT '默认为0-未使用，1-已使用' DEFAULT 0,
    `value` INT NOT NULL  COMMENT '面额',
    `created_time` DATETIME(6) NOT NULL  COMMENT '卡密创建时间' DEFAULT CURRENT_TIMESTAMP(6),
    `used_time` DATETIME(6) NOT NULL  COMMENT '卡密使用时间' DEFAULT CURRENT_TIMESTAMP(6)
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `cakey_vip` (
    `id` BIGINT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `password` VARCHAR(255) NOT NULL  COMMENT '密钥',
    `is_used` SMALLINT NOT NULL  COMMENT '默认为0-未使用，1-已使用' DEFAULT 0,
    `type` INT NOT NULL  COMMENT '哪一类型的VIP' DEFAULT 0,
    `days` INT NOT NULL  COMMENT 'VIP有效时长，单位：天' DEFAULT 0,
    `created_time` DATETIME(6) NOT NULL  COMMENT '卡密创建时间' DEFAULT CURRENT_TIMESTAMP(6),
    `used_time` DATETIME(6) NOT NULL  COMMENT '卡密使用时间' DEFAULT CURRENT_TIMESTAMP(6)
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `aerich` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `version` VARCHAR(255) NOT NULL,
    `app` VARCHAR(100) NOT NULL,
    `content` JSON NOT NULL
) CHARACTER SET utf8mb4;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """
