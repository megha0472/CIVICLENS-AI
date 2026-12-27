import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).with_name('civic_lens.db')

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL,
            location TEXT NOT NULL,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            urgency_score INTEGER NOT NULL,
            summary TEXT NOT NULL,
            department TEXT NOT NULL,
            action_plan TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            duplicate_of TEXT,
            image_name TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')
        con.execute('CREATE INDEX IF NOT EXISTS idx_cases_location ON cases(location)')

def create_case(data):
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with connect() as con:
        con.execute('''INSERT INTO cases
        (case_id,description,location,category,urgency,urgency_score,summary,department,action_plan,status,duplicate_of,image_name,created_at,updated_at)
        VALUES (?,?,?,?,?,?,?,?,?,'Open',?,?,?,?)''', (
            data['case_id'], data['description'], data['location'], data['category'], data['urgency'],
            int(data['urgency_score']), data['summary'], data['department'], data['action_plan'],
            data.get('duplicate_of'), data.get('image_name'), now, now))

def get_cases():
    with connect() as con:
        return [dict(r) for r in con.execute('SELECT * FROM cases ORDER BY created_at DESC').fetchall()]

def get_case(case_id):
    with connect() as con:
        row = con.execute('SELECT * FROM cases WHERE case_id=?', (case_id,)).fetchone()
        return dict(row) if row else None

def update_status(case_id, status):
    if status not in {'Open','In Progress','Resolved'}:
        raise ValueError('Invalid status')
    with connect() as con:
        cur = con.execute('UPDATE cases SET status=?, updated_at=? WHERE case_id=?',
                          (status, datetime.now(timezone.utc).isoformat(timespec='seconds'), case_id))
        return cur.rowcount > 0
