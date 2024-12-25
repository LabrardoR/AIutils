"""
db_config.py
存放数据库相关配置信息。如 MySQL，Redis
"""

from app.config.secret import config

mysql_config = {
        'connections': {
            'default': {
                # 'engine': tortoise.backends.asyncpg, # PostgreSQL
                'engine': 'tortoise.backends.mysql', # MySQL or Mariadb
                'credentials': {
                    'host': config.MYSQL_HOST,
                    'port': config.MYSQL_PORT,
                    'user': config.MYSQL_ACCOUNT,
                    'password': config.MYSQL_PASSWORD,
                    'database': 'AIutils',
                }
            },
        },
        'apps': {
            'models': {
                'models': ['app.models.User','app.models.UserRole','app.models.Role','app.models.CAKEY', 'app.models.CAKEY_VIP', "aerich.models"],
                'default_connection': 'default',
            }
        },
        'use_tz': False,
        'time_zone': 'Asia/Shanghai'
    }

