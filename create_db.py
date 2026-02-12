import pymysql

# 数据库初始化脚本
# 该脚本用于连接本地 MySQL 服务器并创建项目所需的数据库
# 仅需在项目首次部署前运行一次

try:
    # 1. 建立与 MySQL 数据库服务器的连接
    # 注意：这里连接的是 MySQL 服务本身，而不是具体的某个数据库
    conn = pymysql.connect(
        host="127.0.0.1",  # 数据库主机地址 (本地)
        user="root",  # 数据库用户名
        password="zhw20060722",  # 数据库密码 (确保与本地配置一致)
        charset="utf8mb4",  # 字符集设置，支持中文和 Emoji 表情
    )

    # 2. 获取游标对象，用于执行 SQL 语句
    cursor = conn.cursor()

    # 3. 执行 SQL 语句创建数据库
    # IF NOT EXISTS: 如果数据库已存在则不报错，直接跳过
    # CHARACTER SET utf8mb4: 指定默认字符集为 utf8mb4 (全量 Unicode 支持)
    # COLLATE utf8mb4_unicode_ci: 指定排序规则，不区分大小写
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS heritage_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    )

    print("Database 'heritage_db' created successfully or already exists.")
    print("数据库 'heritage_db' 创建成功或已存在。")

    # 4. 提交事务 (虽然创建数据库是 DDL，通常自动提交，但显式提交是个好习惯)
    conn.commit()

    # 5. 关闭连接，释放资源
    conn.close()

except Exception as e:
    # 捕获并打印可能出现的错误 (如密码错误、服务未启动等)
    print(f"Error creating database: {e}")
    print(f"创建数据库时发生错误: {e}")
