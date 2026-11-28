import os
from flask import Flask, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Без этого твой основной сайт не сможет отправлять сюда плюс просмотры

@app.route('/')
def home():
    return render_template('index.html')

STATS_FILE = 'visits.txt'

# ... дальше весь твой код (get_visits, add_visit, track) оставь как есть, там всё правильно! ...

def get_visits():
    if not os.path.exists(STATS_FILE):
        return 0
    with open(STATS_FILE, 'r') as f:
        return int(f.read().strip())

def add_visit():
    visits = get_visits() + 1
    with open(STATS_FILE, 'w') as f:
        f.write(str(visits))

# Путь для скрытого счетчика
@app.route('/track')
def track():
    add_visit()
    return "ok"

# Путь для просмотра статистики
@app.route('/admin-stats')
def admin_stats():
    return render_template('stats.html', visits=get_visits())

if __name__ == '__main__':
    app.run(debug=True, port=5000)