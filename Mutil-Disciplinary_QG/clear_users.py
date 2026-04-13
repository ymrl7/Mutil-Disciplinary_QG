import sqlite3

# 连接到数据库
conn = sqlite3.connect('backend/questions.db')
cursor = conn.cursor()

# 删除所有用户数据
cursor.execute('DELETE FROM users')
conn.commit()

# 查看删除后的结果
cursor.execute('SELECT COUNT(*) FROM users')
count = cursor.fetchone()[0]
print(f'用户数据已删除，当前用户数量: {count}')

# 关闭连接
conn.close()