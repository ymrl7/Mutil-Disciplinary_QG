import sqlite3

db_path = "questions.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute('ALTER TABLE questions ADD COLUMN additional_description TEXT')
    print("成功添加 additional_description 字段")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("字段已存在，跳过添加")
    else:
        raise e

conn.commit()
conn.close()
print("数据库迁移完成")
