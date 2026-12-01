import os
import json
from flask import Flask, render_template, request, jsonify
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
REVIEWS_FILE = 'reviews.txt'

def get_visits():
    if not os.path.exists(STATS_FILE):
        return 0
    with open(STATS_FILE, 'r') as f:
        return int(f.read().strip())

def add_visit():
    visits = get_visits() + 1
    with open(STATS_FILE, 'w') as f:
        f.write(str(visits))

def get_reviews():
    if not os.path.exists(REVIEWS_FILE):
        return []
    try:
        with open(REVIEWS_FILE, 'r', encoding='utf-8') as f:
            reviews = json.loads(f.read())
        return reviews if isinstance(reviews, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def add_review(name, text, rating, boiler='', date='', photo=''):
    reviews = get_reviews()
    reviews.insert(0, {
        'name': name,
        'text': text,
        'rating': rating,
        'boiler': boiler,
        'date': date,
        'photo': photo
    })
    with open(REVIEWS_FILE, 'w', encoding='utf-8') as f:
        json.dump(reviews[-100:], f, ensure_ascii=False)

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

@app.route('/reviews')
def reviews():
    return jsonify(get_reviews())

@app.route('/reviews', methods=['POST'])
@limiter.limit("5 per hour")
def create_review():
    data = request.get_json(silent=True) or request.form
    name = str(data.get('name', '')).strip()
    text = str(data.get('text', '')).strip()
    boiler = str(data.get('boiler', '')).strip()
    date = str(data.get('date', '')).strip()
    photo = str(data.get('photo', '')).strip()
    try:
        rating = int(data.get('rating', 5))
    except (TypeError, ValueError):
        rating = 5

    if not (2 <= len(name) <= 50):
        return jsonify({'error': 'Введите имя от 2 до 50 символов'}), 400
    if not (10 <= len(text) <= 1000):
        return jsonify({'error': 'Введите отзыв от 10 до 1000 символов'}), 400
    rating = max(1, min(5, rating))
    if len(photo) > 2_500_000:
        return jsonify({'error': 'Фото слишком большое'}), 400
    add_review(name, text, rating, boiler, date, photo)
    return jsonify({'ok': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
