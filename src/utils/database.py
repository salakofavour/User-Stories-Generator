import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import os

class DatabaseManager:
    def __init__(self, db_path: str = "data/user_stories.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_stories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    title TEXT,
                    persona TEXT,
                    want TEXT,
                    so_that TEXT,
                    full_story TEXT,
                    estimate_hours REAL,
                    context TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_accepted BOOLEAN DEFAULT FALSE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS team_configs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    developers INTEGER,
                    ui_ux_designers INTEGER,
                    testers INTEGER,
                    other_roles TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    story_id INTEGER,
                    feedback_type TEXT,
                    feedback_data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (story_id) REFERENCES user_stories (id)
                )
            ''')
            
            conn.commit()
    
    def save_user_story(self, session_id: str, version: int, story_data: Dict) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO user_stories 
                (session_id, version, title, persona, want, so_that, full_story, estimate_hours, context)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id, version, story_data.get('title', ''),
                story_data.get('persona', ''), story_data.get('want', ''),
                story_data.get('so_that', ''), story_data.get('full_story', ''),
                story_data.get('estimate_hours', 0), story_data.get('context', '')
            ))
            return cursor.lastrowid
    
    def get_user_stories(self, session_id: str) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM user_stories 
                WHERE session_id = ? 
                ORDER BY version DESC, created_at DESC
            ''', (session_id,))
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def save_team_config(self, session_id: str, config: Dict) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO team_configs 
                (session_id, developers, ui_ux_designers, testers, other_roles)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                session_id, config.get('developers', 0),
                config.get('ui_ux_designers', 0), config.get('testers', 0),
                json.dumps(config.get('other_roles', {}))
            ))
            return cursor.lastrowid
    
    def mark_story_accepted(self, story_id: int):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_stories 
                SET is_accepted = TRUE 
                WHERE id = ?
            ''', (story_id,))
    
    def save_feedback(self, story_id: int, feedback_type: str, feedback_data: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO feedback (story_id, feedback_type, feedback_data)
                VALUES (?, ?, ?)
            ''', (story_id, feedback_type, feedback_data))