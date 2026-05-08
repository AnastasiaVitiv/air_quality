import sqlite3
from datetime import datetime
import json

DB_NAME = 'air_quality.db'

def init_db():
    """Створює таблицю в базі даних, якщо її немає"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS air_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            air_value INTEGER,
            window_closed BOOLEAN,
            alarm_status TEXT,
            notification_shown BOOLEAN DEFAULT 0
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully")

def save_reading(air_value, window_closed, alarm_status):
    """Зберігає показники датчика в базу даних"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO air_readings (air_value, window_closed, alarm_status)
        VALUES (?, ?, ?)
    ''', (air_value, window_closed, alarm_status))
    
    conn.commit()
    conn.close()

def get_recent_readings(limit=100):
    """Отримує останні N записів"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT timestamp, air_value, window_closed, alarm_status 
        FROM air_readings 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    # Конвертуємо в список словників
    readings = []
    for row in rows:
        readings.append({
            'timestamp': row[0],
            'air_value': row[1],
            'window_closed': bool(row[2]),
            'alarm_status': row[3]
        })
    
    return readings

def get_latest_reading():
    """Отримує найсвіжіший запис"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT timestamp, air_value, window_closed, alarm_status 
        FROM air_readings 
        ORDER BY timestamp DESC 
        LIMIT 1
    ''')
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'timestamp': row[0],
            'air_value': row[1],
            'window_closed': bool(row[2]),
            'alarm_status': row[3]
        }
    return None

def get_statistics():
    """Отримує статистику (середнє, максимум, мінімум)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            AVG(air_value) as avg_air,
            MAX(air_value) as max_air,
            MIN(air_value) as min_air,
            COUNT(*) as total_readings,
            SUM(CASE WHEN alarm_status = 'warning' THEN 1 ELSE 0 END) as warnings
        FROM air_readings
        WHERE timestamp >= datetime('now', '-1 day')
    ''')
    
    row = cursor.fetchone()
    conn.close()
    
    return {
        'avg_air': round(row[0], 2) if row[0] else 0,
        'max_air': row[1] if row[1] else 0,
        'min_air': row[2] if row[2] else 0,
        'total_readings': row[3] if row[3] else 0,
        'warnings': row[4] if row[4] else 0
    }