from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS `user` (
    `id` CHAR(36) NOT NULL  PRIMARY KEY,
    `account` VARCHAR(100) NOT NULL  COMMENT '账户' DEFAULT '',
    `username` VARCHAR(100) NOT NULL  COMMENT '名称' DEFAULT '',
    `password` VARCHAR(100) NOT NULL  COMMENT '密码' DEFAULT '',
    `phone` VARCHAR(100) NOT NULL  COMMENT '电话号' DEFAULT '',
    `email` VARCHAR(100) NOT NULL  DEFAULT '',
    `gender` SMALLINT NOT NULL  COMMENT '0 为男，1 为女' DEFAULT 0,
    `points` BIGINT NOT NULL  COMMENT '积分' DEFAULT 0,
    `is_admin` SMALLINT NOT NULL  COMMENT '0-不是管理员，1-是管理员' DEFAULT 0
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `role` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `value` INT NOT NULL,
    UNIQUE KEY `uid_role_name_ebde7d` (`name`, `value`)
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `userrole` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `expire_time` DATETIME(6) NOT NULL  COMMENT '会员过期时间',
    `role_id` INT NOT NULL,
    `user_id` CHAR(36) NOT NULL,
    UNIQUE KEY `uid_userrole_user_id_9ce4b0` (`user_id`, `role_id`),
    CONSTRAINT `fk_userrole_role_66597509` FOREIGN KEY (`role_id`) REFERENCES `role` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_userrole_user_ae08216c` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `aerich` (
    `id` INT NOT NULL PRIMARY KEY AUTO_INCREMENT,
    `version` VARCHAR(255) NOT NULL,
    `app` VARCHAR(100) NOT NULL,
    `content` JSON NOT NULL
) CHARACTER SET utf8mb4;
CREATE TABLE IF NOT EXISTS `models.UserRole` (
    `user_id` CHAR(36) NOT NULL,
    `role_id` INT NOT NULL,
    FOREIGN KEY (`user_id`) REFERENCES `user` (`id`) ON DELETE CASCADE,
    FOREIGN KEY (`role_id`) REFERENCES `role` (`id`) ON DELETE CASCADE,
    UNIQUE KEY `uidx_models.User_user_id_933eab` (`user_id`, `role_id`)
) CHARACTER SET utf8mb4;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """
