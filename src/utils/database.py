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
            
            # Check if we need to migrate existing database
            self._migrate_database(cursor)
            
            # Create epics table first
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS epics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    business_objective TEXT,
                    acceptance_criteria TEXT,
                    priority TEXT DEFAULT 'Medium',
                    status TEXT DEFAULT 'Draft',
                    estimated_weeks INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_accepted BOOLEAN DEFAULT FALSE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_stories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    epic_id INTEGER NOT NULL,
                    version INTEGER NOT NULL,
                    title TEXT,
                    persona TEXT,
                    want TEXT,
                    so_that TEXT,
                    full_story TEXT,
                    acceptance_criteria TEXT,
                    estimate_hours REAL,
                    story_points INTEGER,
                    priority TEXT DEFAULT 'Medium',
                    status TEXT DEFAULT 'Draft',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_accepted BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (epic_id) REFERENCES epics (id)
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
    
    def _migrate_database(self, cursor):
        """Handle database migration for existing databases"""
        try:
            # Check if epics table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='epics'")
            epics_exists = cursor.fetchone() is not None
            
            # Check if user_stories has all required columns
            cursor.execute("PRAGMA table_info(user_stories)")
            columns = [row[1] for row in cursor.fetchall()]
            
            required_columns = {
                'epic_id': 'INTEGER',
                'acceptance_criteria': 'TEXT DEFAULT "[]"',
                'story_points': 'INTEGER DEFAULT 0',
                'priority': 'TEXT DEFAULT "Medium"',
                'status': 'TEXT DEFAULT "Draft"'
            }
            
            missing_columns = {col: definition for col, definition in required_columns.items() if col not in columns}
            
            if not epics_exists:
                print("Creating epics table...")
                # Epics table will be created by the normal init process
                pass
            
            if missing_columns:
                print(f"Migrating user_stories table to add {len(missing_columns)} missing columns...")
                
                # Add missing columns one by one
                for col_name, col_definition in missing_columns.items():
                    try:
                        cursor.execute(f"ALTER TABLE user_stories ADD COLUMN {col_name} {col_definition}")
                        print(f"Added column: {col_name}")
                    except Exception as e:
                        print(f"Column {col_name} may already exist: {e}")
                
                # Create a default epic for existing stories if needed
                if 'epic_id' in missing_columns:
                    cursor.execute("SELECT COUNT(*) FROM user_stories WHERE epic_id IS NULL")
                    orphaned_stories = cursor.fetchone()[0]
                    
                    if orphaned_stories > 0:
                        cursor.execute('''
                            INSERT INTO epics 
                            (session_id, title, description, business_objective, acceptance_criteria, priority, estimated_weeks)
                            VALUES ('migration', 'Migrated Stories', 'Stories migrated from previous version', 
                                   'Maintain existing user stories', '[]', 'Medium', 4)
                        ''')
                        
                        # Get the created epic ID
                        migration_epic_id = cursor.lastrowid
                        
                        # Update all existing stories to reference the migration epic
                        cursor.execute("UPDATE user_stories SET epic_id = ? WHERE epic_id IS NULL", (migration_epic_id,))
                        
                        print(f"Migration completed. {cursor.rowcount} stories assigned to migration epic.")
                
                print("Database migration completed successfully.")
            
        except Exception as e:
            print(f"Migration error (this may be normal for new databases): {e}")
    
    def save_epic(self, session_id: str, epic_data: Dict) -> int:
        """Save an epic to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO epics 
                (session_id, title, description, business_objective, acceptance_criteria, priority, estimated_weeks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id, epic_data.get('title', ''),
                epic_data.get('description', ''), epic_data.get('business_objective', ''),
                json.dumps(epic_data.get('acceptance_criteria', [])),
                epic_data.get('priority', 'Medium'), epic_data.get('estimated_weeks', 0)
            ))
            return cursor.lastrowid
    
    def get_epics(self, session_id: str) -> List[Dict]:
        """Get all epics for a session"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM epics 
                WHERE session_id = ? 
                ORDER BY created_at DESC
            ''', (session_id,))
            
            columns = [description[0] for description in cursor.description]
            epics = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for epic in epics:
                try:
                    epic['acceptance_criteria'] = json.loads(epic.get('acceptance_criteria', '[]'))
                except:
                    epic['acceptance_criteria'] = []
            
            return epics
    
    def update_epic(self, epic_id: int, **updates):
        """Update an epic"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Build dynamic update query
            set_clauses = []
            values = []
            
            for key, value in updates.items():
                if key == 'acceptance_criteria':
                    set_clauses.append(f"{key} = ?")
                    values.append(json.dumps(value))
                else:
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
            
            set_clauses.append("updated_at = ?")
            values.append(datetime.now().isoformat())
            values.append(epic_id)
            
            query = f"UPDATE epics SET {', '.join(set_clauses)} WHERE id = ?"
            cursor.execute(query, values)
    
    def save_user_story(self, session_id: str, epic_id: int, story_data: Dict) -> int:
        """Save a user story to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO user_stories 
                (session_id, epic_id, version, title, persona, want, so_that, full_story, 
                 acceptance_criteria, estimate_hours, story_points, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id, epic_id, story_data.get('version', 1), story_data.get('title', ''),
                story_data.get('persona', ''), story_data.get('want', ''),
                story_data.get('so_that', ''), story_data.get('full_story', ''),
                json.dumps(story_data.get('acceptance_criteria', [])),
                story_data.get('estimate_hours', 0), story_data.get('story_points', 0),
                story_data.get('priority', 'Medium')
            ))
    
    def save_user_story_legacy(self, session_id: str, story_set_id: str, story_data: Dict) -> int:
        """Legacy method for backward compatibility with old story sets"""
        # For legacy support, use the migration epic or create a new one
        try:
            # Try to find the migration epic or create one for this session
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id FROM epics WHERE session_id = ? AND title = 'Legacy Story Set' LIMIT 1",
                    (session_id,)
                )
                result = cursor.fetchone()
                
                if result:
                    epic_id = result[0]
                else:
                    # Create a legacy epic for this story set
                    cursor.execute('''
                        INSERT INTO epics 
                        (session_id, title, description, business_objective, acceptance_criteria, priority, estimated_weeks)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        session_id, 'Legacy Story Set', f'Legacy story set: {story_set_id}',
                        'Maintain backward compatibility', '[]', 'Medium', 2
                    ))
                    epic_id = cursor.lastrowid
            
            # Now save the story with the epic_id
            return self.save_user_story(session_id, epic_id, story_data)
            
        except Exception as e:
            print(f"Error in legacy save: {e}")
            return 0
            return cursor.lastrowid
    
    def get_user_stories_by_epic(self, epic_id: int) -> List[Dict]:
        """Get all user stories for an epic"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM user_stories 
                WHERE epic_id = ? 
                ORDER BY created_at DESC
            ''', (epic_id,))
            
            columns = [description[0] for description in cursor.description]
            stories = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for story in stories:
                try:
                    story['acceptance_criteria'] = json.loads(story.get('acceptance_criteria', '[]'))
                except:
                    story['acceptance_criteria'] = []
            
            return stories
    
    def get_user_stories(self, session_id: str) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT us.*, e.title as epic_title FROM user_stories us
                LEFT JOIN epics e ON us.epic_id = e.id
                WHERE us.session_id = ? 
                ORDER BY us.created_at DESC
            ''', (session_id,))
            
            columns = [description[0] for description in cursor.description]
            stories = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for story in stories:
                try:
                    story['acceptance_criteria'] = json.loads(story.get('acceptance_criteria', '[]'))
                except:
                    story['acceptance_criteria'] = []
            
            return stories
    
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
    
    def mark_epic_accepted(self, epic_id: int):
        """Mark an epic as accepted"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE epics 
                SET is_accepted = TRUE, status = 'Accepted', updated_at = ?
                WHERE id = ?
            ''', (datetime.now().isoformat(), epic_id))
    
    def mark_story_accepted(self, story_id: int):
        """Mark a user story as accepted"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_stories 
                SET is_accepted = TRUE, status = 'Accepted'
                WHERE id = ?
            ''', (story_id,))
    
    def save_feedback(self, story_id: int, feedback_type: str, feedback_data: str):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO feedback (story_id, feedback_type, feedback_data)
                VALUES (?, ?, ?)
            ''', (story_id, feedback_type, feedback_data))
    
    def get_accepted_epics(self, session_id: str) -> List[Dict]:
        """Get all accepted epics for learning"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM epics 
                WHERE session_id = ? AND is_accepted = TRUE
                ORDER BY created_at DESC
            ''', (session_id,))
            
            columns = [description[0] for description in cursor.description]
            epics = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for epic in epics:
                try:
                    epic['acceptance_criteria'] = json.loads(epic.get('acceptance_criteria', '[]'))
                except:
                    epic['acceptance_criteria'] = []
            
            return epics
    
    def get_accepted_stories(self, session_id: str) -> List[Dict]:
        """Get all accepted user stories for learning"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT us.*, e.title as epic_title FROM user_stories us
                LEFT JOIN epics e ON us.epic_id = e.id
                WHERE us.session_id = ? AND us.is_accepted = TRUE
                ORDER BY us.created_at DESC
            ''', (session_id,))
            
            columns = [description[0] for description in cursor.description]
            stories = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for story in stories:
                try:
                    story['acceptance_criteria'] = json.loads(story.get('acceptance_criteria', '[]'))
                except:
                    story['acceptance_criteria'] = []
            
            return stories
    
    def save_learning_insights(self, session_id: str, insights: str):
        """Save AI learning insights from accepted epics/stories"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create learning_insights table if it doesn't exist
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS learning_insights (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    insights TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                INSERT INTO learning_insights (session_id, insights)
                VALUES (?, ?)
            ''', (session_id, insights))
    
    def create_epic_version(self, epic_id: int, version_data: Dict) -> int:
        """Create a version snapshot of an epic and its stories"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create epic_versions table if it doesn't exist
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS epic_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    epic_id INTEGER NOT NULL,
                    version_number INTEGER NOT NULL,
                    epic_data TEXT NOT NULL,
                    stories_data TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (epic_id) REFERENCES epics (id)
                )
            ''')
            
            # Get current version number
            cursor.execute(
                'SELECT MAX(version_number) FROM epic_versions WHERE epic_id = ?',
                (epic_id,)
            )
            result = cursor.fetchone()
            next_version = (result[0] or 0) + 1
            
            # Save version
            cursor.execute('''
                INSERT INTO epic_versions (epic_id, version_number, epic_data, stories_data)
                VALUES (?, ?, ?, ?)
            ''', (
                epic_id, next_version,
                json.dumps(version_data.get('epic', {})),
                json.dumps(version_data.get('stories', []))
            ))
            
            return cursor.lastrowid
    
    def get_epic_versions(self, epic_id: int) -> List[Dict]:
        """Get all versions of an epic"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM epic_versions 
                WHERE epic_id = ? 
                ORDER BY version_number DESC
            ''', (epic_id,))
            
            columns = [description[0] for description in cursor.description]
            versions = [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            # Parse JSON fields
            for version in versions:
                try:
                    version['epic_data'] = json.loads(version.get('epic_data', '{}'))
                    version['stories_data'] = json.loads(version.get('stories_data', '[]'))
                except:
                    version['epic_data'] = {}
                    version['stories_data'] = []
            
            return versions