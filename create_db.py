import pymysql

try:
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS project1")
            print("Database 'project1' created successfully (or already exists).")
    finally:
        connection.close()
except Exception as e:
    print(f"Error: {e}")
