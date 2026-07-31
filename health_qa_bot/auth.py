import sqlite3
import bcrypt
import secrets

DB_PATH = "health_users.db"

def init_db():
    """Initializes the database and ensures all required tables exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS past_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            question TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            UNIQUE(user_id, question)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT NOT NULL UNIQUE,
            expires_at TIMESTAMP DEFAULT (datetime('now', '+30 days')),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    
    # Create indexes for optimized user-specific querying performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_chat_messages_user_id ON chat_messages(user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_past_questions_user_id ON past_questions(user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON user_sessions(user_id)")
    
    conn.commit()
    conn.close()

def register_user(username, email, password):
    """Registers a new user with hashed password."""
    if not username or not email or not password:
        return False, "All fields are required."
    
    username = username.strip()
    email = email.strip()
    
    # Basic validation
    if len(username) < 3:
        return False, "Username must be at least 3 characters long."
    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if username or email already exists
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            return False, "Username is already taken."
            
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return False, "Email is already registered."

        # Hash password securely
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
        
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, hashed)
        )
        conn.commit()
        return True, "Registration successful! Please sign in."
    except Exception as e:
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()

def login_user(username_or_email, password):
    """Logs in a user by verifying credentials against stored hash."""
    if not username_or_email or not password:
        return None, "All fields are required."
        
    username_or_email = username_or_email.strip()
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Query user by username or email
        cursor.execute(
            "SELECT id, username, email, password_hash FROM users WHERE username = ? OR email = ?",
            (username_or_email, username_or_email)
        )
        user = cursor.fetchone()
        
        if not user:
            return None, "Invalid username/email or password."
            
        user_id, username, email, password_hash = user
        
        # Verify the password
        if bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8')):
            return {"id": user_id, "username": username, "email": email}, "Login successful!"
        else:
            return None, "Invalid username/email or password."
    except Exception as e:
        return None, f"Database error: {str(e)}"
    finally:
        conn.close()

def save_chat_message(user_id, role, content):
    """Saves a single chat message for a user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO chat_messages (user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content)
        )
        conn.commit()
    except Exception as e:
        print(f"Error saving message: {e}")
    finally:
        conn.close()

def save_past_question(user_id, question):
    """Saves a past question for a user, avoiding duplicates."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT OR IGNORE INTO past_questions (user_id, question) VALUES (?, ?)",
            (user_id, question)
        )
        conn.commit()
    except Exception as e:
        print(f"Error saving past question: {e}")
    finally:
        conn.close()

def get_chat_history(user_id):
    """Retrieves all chat messages for a user in chronological order."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    messages = []
    try:
        cursor.execute(
            "SELECT role, content FROM chat_messages WHERE user_id = ? ORDER BY id ASC",
            (user_id,)
        )
        for role, content in cursor.fetchall():
            messages.append({"role": role, "content": content})
    except Exception as e:
        print(f"Error loading chat history: {e}")
    finally:
        conn.close()
    return messages

def get_past_questions(user_id):
    """Retrieves all past questions for a user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    questions = []
    try:
        cursor.execute(
            "SELECT question FROM past_questions WHERE user_id = ? ORDER BY id ASC",
            (user_id,)
        )
        for (question,) in cursor.fetchall():
            questions.append(question)
    except Exception as e:
        print(f"Error loading past questions: {e}")
    finally:
        conn.close()
    return questions

def clear_user_chat(user_id):
    """Deletes all chat messages and past questions for a user."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM chat_messages WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM past_questions WHERE user_id = ?", (user_id,))
        conn.commit()
    except Exception as e:
        print(f"Error clearing chat: {e}")
    finally:
        conn.close()

def change_password(user_id, old_password, new_password):
    """Changes password for a user after verifying their old password."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            return False, "User not found."
        
        stored_hash = row[0]
        if bcrypt.checkpw(old_password.encode('utf-8'), stored_hash.encode('utf-8')):
            # Hash new password
            salt = bcrypt.gensalt()
            new_hash = bcrypt.hashpw(new_password.encode('utf-8'), salt).decode('utf-8')
            
            cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))
            conn.commit()
            return True, "Password successfully updated!"
        else:
            return False, "Incorrect current password."
    except Exception as e:
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()

def delete_user_account(user_id):
    """Permanently deletes a user's account and all associated sessions and chat history."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Delete dependent data
        cursor.execute("DELETE FROM chat_messages WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM past_questions WHERE user_id = ?", (user_id,))
        cursor.execute("DELETE FROM user_sessions WHERE user_id = ?", (user_id,))
        # Then delete the user
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        return True, "Account deleted successfully."
    except Exception as e:
        return False, f"Database error: {str(e)}"
    finally:
        conn.close()

def create_session(user_id):
    """Generates a secure random session token, stores it in the database, and returns it."""
    token = secrets.token_hex(16)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Clean up old expired sessions for this user first
        cursor.execute("DELETE FROM user_sessions WHERE user_id = ? AND expires_at < datetime('now')", (user_id,))
        cursor.execute("INSERT INTO user_sessions (user_id, token) VALUES (?, ?)", (user_id, token))
        conn.commit()
        return token
    except Exception as e:
        print(f"Error creating session: {e}")
        return None
    finally:
        conn.close()

def validate_session(token):
    """Validates the session token. Returns the user dict if valid and active, else None."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Check if the token is valid and not expired
        cursor.execute("""
            SELECT u.id, u.username, u.email 
            FROM user_sessions s
            JOIN users u ON s.user_id = u.id
            WHERE s.token = ? AND s.expires_at > datetime('now')
        """, (token,))
        row = cursor.fetchone()
        if row:
            return {"id": row[0], "username": row[1], "email": row[2]}
        return None
    except Exception as e:
        print(f"Error validating session: {e}")
        return None
    finally:
        conn.close()

def delete_session(token):
    """Deletes a session token from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM user_sessions WHERE token = ?", (token,))
        conn.commit()
    except Exception as e:
        print(f"Error deleting session: {e}")
    finally:
        conn.close()

# Auto-initialize database on load
init_db()
