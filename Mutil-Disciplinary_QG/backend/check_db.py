import sqlite3

conn = sqlite3.connect('questions.db')
cursor = conn.cursor()

cursor.execute('SELECT id, subject, difficulty, question_type, knowledge_point FROM questions LIMIT 5')
rows = cursor.fetchall()

print('Database data:')
for row in rows:
    print(f'ID: {row[0]}, Subject: {row[1]}, Difficulty: {row[2]}, Type: {row[3]}, Knowledge: {row[4]}')

conn.close()
