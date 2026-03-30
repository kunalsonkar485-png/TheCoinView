from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import requests 

app = Flask(__name__)
app.secret_key = 'coinview_secret_key'

TICKER_API_BASE = "https://api.binance.com/api/v3/ticker/price?symbol="

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS coins 
                      (id INTEGER PRIMARY KEY, name TEXT, symbol TEXT)''')
    
    # Pure 10 coins ki list
    coins = [
        (1, 'Bitcoin', 'BTC'), (2, 'Ethereum', 'ETH'), (3, 'Solana', 'SOL'), 
        (4, 'Binance Coin', 'BNB'), (5, 'Cardano', 'ADA'), (6, 'XRP', 'XRP'),
        (7, 'Dogecoin', 'DOGE'), (8, 'Toncoin', 'TON'), (9, 'Polkadot', 'DOT'),
        (10, 'Shiba Inu', 'SHIB')
    ]
    cursor.executemany('INSERT OR REPLACE INTO coins VALUES (?,?,?)', coins)
    conn.commit()
    conn.close()

def fetch_live_prices(coins):
    priced_coins = []
    for coin in coins:
        symbol = coin[2] + "USDT" 
        api_url = f"{TICKER_API_BASE}{symbol}"
        try:
            response = requests.get(api_url, timeout=2)
            data = response.json()
            price = float(data['price'])
            formatted_price = f"${price:,.2f}"
            priced_coins.append({"name": coin[1], "symbol": coin[2], "price": formatted_price})
        except:
            priced_coins.append({"name": coin[1], "symbol": coin[2], "price": "Loading..."})
    return priced_coins

@app.route('/')
def home():
    if 'user' in session:
        return render_template('index.html', username=session['user'])
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        try:
            conn = sqlite3.connect('database.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except:
            return "Username already exists!"
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        if user and check_password_hash(user[2], password):
            session['user'] = username
            return redirect(url_for('home'))
        return "Invalid details!"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/api/coins')
def get_coins():
    if 'user' not in session: return jsonify([])
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM coins")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(fetch_live_prices(rows))

# CRITICAL: Yeh part check karein, iske bina server start nahi hoga
if __name__ == '__main__':
    init_db()
    print("Server is starting on http://127.0.0.1:5000") # Confirm karne ke liye
    app.run(debug=True, port=5000)