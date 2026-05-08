from flask import Flask, render_template, request, jsonify
from datetime import datetime
import database as db

app = Flask(__name__)

# Ініціалізація бази даних
db.init_db()

@app.route('/')
def index():
    """Головна сторінка"""
    return render_template('index.html')

@app.route('/data', methods=['GET'])
def receive_data():
    """Приймає дані з ESP32"""
    try:
        air_value = request.args.get('air', type=int)
        window_status = request.args.get('window', type=str)
        
        # Конвертуємо рядок '1'/'0' або 'true'/'false' в булеве значення
        window_closed = window_status.lower() in ['true', '1', 'closed']
        
        # Визначаємо стан тривоги
        threshold = 200
        air_bad = air_value >= threshold
        
        alarm_status = ""
        if air_bad and window_closed:
            alarm_status = "warning"
        
        # Зберігаємо в базу даних
        db.save_reading(air_value, window_closed, alarm_status)
        
        # Отримуємо останні 100 записів для відображення
        recent_data = db.get_recent_readings(100)
        
        return jsonify({
            "status": "success",
            "air_value": air_value,
            "window_closed": window_closed,
            "alarm_status": alarm_status,
            "recent_data": recent_data
        }), 200
        
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/latest')
def get_latest():
    """API для отримання останнього запису (для AJAX)"""
    latest = db.get_latest_reading()
    return jsonify(latest)

@app.route('/api/history')
def get_history():
    """API для отримання історії даних"""
    limit = request.args.get('limit', 100, type=int)
    history = db.get_recent_readings(limit)
    return jsonify(history)

@app.route('/api/statistics')
def get_statistics():
    """API для отримання статистики"""
    stats = db.get_statistics()
    return jsonify(stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)