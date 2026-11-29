import os
from flask import Flask, render_template
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

app = Flask(__name__)
CORS(app) # Без этого твой основной сайт не сможет отправлять сюда плюс просмотры

# 1. Подключаем защиту от спама (F5) по IP-адресу
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["1000 per day"] # Общий лимит, чтобы сервер не положили DDoS-атакой
)

@app.route('/')
def home():
    return render_template('index.html')

STATS_FILE = 'visits.txt'

def get_visits():
    if not os.path.exists(STATS_FILE):
        return 0
    with open(STATS_FILE, 'r') as f:
        return int(f.read().strip())

def add_visit():
    visits = get_visits() + 1
    with open(STATS_FILE, 'w') as f:
        f.write(str(visits))

# 2. ЗАЩИТА ОТ F5: Защищаем счетчик
# Теперь, если человек жмет F5 как сумасшедший, засчитается только 1 просмотр в минуту
@app.route('/track')
@limiter.limit("1 per minute") 
def track():
    add_visit()
    return "ok"

# Путь для просмотра статистики
@app.route('/admin-stats')
def admin_stats():
    return render_template('stats.html', visits=get_visits())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
