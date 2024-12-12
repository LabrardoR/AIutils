"""
db_config.py
存放数据库相关配置信息。如 MySQL，Redis
"""
from app.secret import SERVER_ADDRESS, MYSQL_ACCOUNT, MYSQL_PASSWORD

mysql_config = {
        'connections': {
            'default': {
                # 'engine': tortoise.backends.asyncpg, # PostgreSQL
                'engine': 'tortoise.backends.mysql', # MySQL or Mariadb
                'credentials': {
                    'host': SERVER_ADDRESS,
                    'port': '3306',
                    'user': MYSQL_ACCOUNT,
                    'password': MYSQL_PASSWORD,
                    'database': 'AIutils',
                }
            },
        },
        'apps': {
            'models': {
                'models': ['app.models.User','app.models.UserRole','app.models.Role','app.models.CAKEY', "aerich.models"],
                'default_connection': 'default',
            }
        },
        'use_tz': False,
        'time_zone': 'Asia/Shanghai'
    }

# 用于在 Redis 中区分存储的数据是属于哪一业务
REDIS_USER_REGISTER_CODE = 'user:register:code:'
REDIS_USER_LOGIN_CODE = 'user:login:code:'
REDIS_USER_RESET_CODE = 'user:reset:code:'