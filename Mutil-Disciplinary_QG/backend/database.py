import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import json


class Database:
    def __init__(self, db_path: str = "questions.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                api_key TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'api_key' not in columns:
            cursor.execute('ALTER TABLE users ADD COLUMN api_key TEXT')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS verification_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                code TEXT NOT NULL,
                type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                used BOOLEAN DEFAULT FALSE
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                subject TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question_type TEXT NOT NULL,
                knowledge_point TEXT,
                additional_description TEXT,
                question TEXT NOT NULL,
                options TEXT,
                answer TEXT NOT NULL,
                explanation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_user(self, phone: str, email: str, hashed_password: str) -> Optional[int]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            cursor.execute('''
                INSERT INTO users (phone, email, password, created_at)
                VALUES (?, ?, ?, ?)
            ''', (phone, email, hashed_password, now))
            
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_user_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE phone = ?", (phone,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            user_dict = dict(zip(columns, row))
            conn.close()
            return user_dict
        
        conn.close()
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            user_dict = dict(zip(columns, row))
            conn.close()
            return user_dict
        
        conn.close()
        return None
    
    def save_question(self, subject: str, difficulty: str, question_type: str,
                   knowledge_point: str, additional_description: str, question_data: Dict[str, Any],
                   user_id: Optional[int] = None) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        options_json = json.dumps(question_data.get('options', []), ensure_ascii=False)
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO questions (user_id, subject, difficulty, question_type, knowledge_point, additional_description, question, options, answer, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id,
            subject,
            difficulty,
            question_type,
            knowledge_point,
            additional_description,
            question_data.get('question', ''),
            options_json,
            question_data.get('answer', ''),
            question_data.get('explanation', ''),
            now
        ))
        
        conn.commit()
        question_id = cursor.lastrowid
        conn.close()
        
        return question_id
    
    def get_questions(self, user_id: Optional[int] = None,
                   subject: Optional[str] = None, 
                   difficulty: Optional[str] = None,
                   question_type: Optional[str] = None,
                   knowledge_point: Optional[str] = None,
                   limit: int = 100) -> List[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM questions WHERE 1=1"
        params = []
        
        if user_id is not None:
            query += " AND user_id = ?"
            params.append(user_id)
        
        if subject:
            query += " AND subject = ?"
            params.append(subject)
        
        if difficulty:
            query += " AND difficulty = ?"
            params.append(difficulty)
        
        if question_type:
            query += " AND question_type = ?"
            params.append(question_type)
        
        if knowledge_point and knowledge_point.strip():
            query += " AND knowledge_point IS NOT NULL AND knowledge_point LIKE ?"
            params.append(f"%{knowledge_point}%")
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        columns = [description[0] for description in cursor.description]
        questions = []
        
        for row in rows:
            question_dict = dict(zip(columns, row))
            if question_dict['options']:
                question_dict['options'] = json.loads(question_dict['options'])
            questions.append(question_dict)
        
        conn.close()
        return questions
    
    def get_question_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM questions WHERE id = ?", (question_id,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            question_dict = dict(zip(columns, row))
            if question_dict['options']:
                question_dict['options'] = json.loads(question_dict['options'])
            conn.close()
            return question_dict
        
        conn.close()
        return None
    
    def delete_question(self, question_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
        affected_rows = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected_rows > 0
    
    def get_statistics(self) -> Dict[str, Any]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM questions")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT subject, COUNT(*) as count FROM questions GROUP BY subject")
        subject_stats = [{'subject': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        cursor.execute("SELECT difficulty, COUNT(*) as count FROM questions GROUP BY difficulty")
        difficulty_stats = [{'difficulty': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total': total,
            'by_subject': subject_stats,
            'by_difficulty': difficulty_stats
        }
    
    def save_verification_code(self, email: str, code: str, code_type: str, expires_minutes: int = 5) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        expires_at = datetime.now() + timedelta(minutes=expires_minutes)
        
        try:
            cursor.execute('''
                INSERT INTO verification_codes (email, code, type, expires_at)
                VALUES (?, ?, ?, ?)
            ''', (email, code, code_type, expires_at))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def verify_code(self, email: str, code: str, code_type: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, used, expires_at FROM verification_codes
            WHERE email = ? AND code = ? AND type = ?
            ORDER BY created_at DESC LIMIT 1
        ''', (email, code, code_type))
        
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
        
        code_id, used, expires_at = row
        
        if used:
            conn.close()
            return False
        
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at.replace(' ', 'T'))
        
        if datetime.now() > expires_at:
            conn.close()
            return False
        
        cursor.execute('UPDATE verification_codes SET used = TRUE WHERE id = ?', (code_id,))
        conn.commit()
        conn.close()
        
        return True
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            user_dict = dict(zip(columns, row))
            conn.close()
            return user_dict
        
        conn.close()
        return None
    
    def update_password(self, user_id: int, new_password: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE users SET password = ? WHERE id = ?', (new_password, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def update_api_key(self, user_id: int, api_key: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE users SET api_key = ? WHERE id = ?', (api_key, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            return False
    
    def get_api_key(self, user_id: int) -> Optional[str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT api_key FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return row[0]
        return None


db = Database()
