import sqlite3
from flask import current_app, g

def get_db():
    if 'db' not in g:
        g.db=sqlite3.connect(current_app.config['DATABASE'], timeout=15)
        g.db.row_factory=sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
        g.db.execute('PRAGMA journal_mode=WAL')
    return g.db

def init_db():
    db=get_db()
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,phone TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS profiles(user_id INTEGER PRIMARY KEY,phone TEXT DEFAULT '',city TEXT DEFAULT '',preferences TEXT DEFAULT '',FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY AUTOINCREMENT,booking_code TEXT UNIQUE NOT NULL,user_id INTEGER NOT NULL,service TEXT NOT NULL,title TEXT NOT NULL,details TEXT DEFAULT '',amount REAL NOT NULL,status TEXT NOT NULL DEFAULT 'Confirmed',travel_date TEXT DEFAULT '',created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,title TEXT NOT NULL,message TEXT NOT NULL,read INTEGER DEFAULT 0,created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE TABLE IF NOT EXISTS saved_items(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,service TEXT NOT NULL,item_key TEXT NOT NULL,title TEXT NOT NULL,UNIQUE(user_id,service,item_key),FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE);
    CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(user_id,created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id,read);
    ''')
    db.commit()

def close_db(e=None):
    db=g.pop('db',None)
    if db is not None: db.close()
