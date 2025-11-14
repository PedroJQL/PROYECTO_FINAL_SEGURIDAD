from flask import Flask, render_template, request, jsonify
import sqlite3
import html
import os
import atexit

app = Flask(__name__)

# Configuración de seguridad básica
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Base de datos simple para demostración
def init_db():
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, name TEXT, email TEXT)''')
    # Insertar datos de ejemplo
    c.execute("INSERT OR IGNORE INTO users (name, email) VALUES ('admin', 'admin@example.com')")
    c.execute("INSERT OR IGNORE INTO users (name, email) VALUES ('user1', 'user1@example.com')")
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    # Ejemplo vulnerable a XSS (para demostración)
    query = request.args.get('q', '')
    return render_template('search.html', query=query)

@app.route('/search_safe')
def search_safe():
    # Versión segura con sanitización
    query = request.args.get('q', '')
    safe_query = html.escape(query)  # Sanitización para prevenir XSS
    return render_template('search.html', query=safe_query)

@app.route('/users')
def get_users():
    # Ejemplo vulnerable a SQL Injection (para demostración)
    user_id = request.args.get('id', '')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE - No usar en producción!
    try:
        c.execute(f"SELECT * FROM users WHERE id = {user_id}")
        users = c.fetchall()
    except Exception as e:
        users = [("Error", str(e))]
    finally:
        conn.close()
    
    return jsonify(users)

@app.route('/users_safe')
def get_users_safe():
    # Versión segura con parámetros preparados
    user_id = request.args.get('id', '')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # SEGURO - Usar parámetros preparados
    c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    users = c.fetchall()
    conn.close()
    
    return jsonify(users)

@app.route('/api/data')
def api_data():
    # Endpoint de API simple
    return jsonify({"message": "Datos de la API", "status": "success"})

@app.route('/health')
def health():
    # Endpoint de salud para monitoreo
    return jsonify({"status": "healthy"})

def create_app():
    init_db()
    return app

if __name__ == '__main__':
    init_db()
    # En producción, usar: waitress o gunicorn
    app.run(host='0.0.0.0', port=5000, debug=False)  # debug=False para producción