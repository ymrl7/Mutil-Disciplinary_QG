import sqlite3

conn = sqlite3.connect('questions.db')
cursor = conn.cursor()

try:
    cursor.execute('ALTER TABLE questions ADD COLUMN knowledge_point TEXT')
    print("知识点字段添加成功")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("知识点字段已存在")
    else:
        print(f"错误: {e}")

conn.commit()
conn.close()
