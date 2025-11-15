from flask import Flask, render_template, request, jsonify, session, make_response
import sqlite3
import html
import os
import atexit
import subprocess
import pickle
import base64
import xml.etree.ElementTree as ET
from functools import wraps

app = Flask(__name__)

# Configuración de seguridad básica
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Base de datos simple para demostración
def init_db():
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # Eliminar tablas existentes si existen (para recrear con esquema correcto)
    c.execute('DROP TABLE IF EXISTS files')
    c.execute('DROP TABLE IF EXISTS comments')
    c.execute('DROP TABLE IF EXISTS users')
    
    # Crear tablas con esquema completo
    c.execute('''CREATE TABLE users
                 (id INTEGER PRIMARY KEY, name TEXT, email TEXT, password TEXT, role TEXT)''')
    c.execute('''CREATE TABLE comments
                 (id INTEGER PRIMARY KEY, user_id INTEGER, comment TEXT)''')
    c.execute('''CREATE TABLE files
                 (id INTEGER PRIMARY KEY, filename TEXT, content TEXT)''')
    
    # Insertar datos de ejemplo
    c.execute("INSERT INTO users (name, email, password, role) VALUES ('admin', 'admin@example.com', 'admin123', 'admin')")
    c.execute("INSERT INTO users (name, email, password, role) VALUES ('user1', 'user1@example.com', 'password123', 'user')")
    c.execute("INSERT INTO users (name, email, password, role) VALUES ('user2', 'user2@example.com', 'pass456', 'user')")
    c.execute("INSERT INTO comments (user_id, comment) VALUES (1, 'Este es un comentario de prueba')")
    c.execute("INSERT INTO files (filename, content) VALUES ('config.txt', 'DATABASE_PASSWORD=secret123')")
    c.execute("INSERT INTO files (filename, content) VALUES ('notes.txt', 'Información confidencial del proyecto')")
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

# ============================================
# VULNERABILIDADES GRAVES PARA DEMOSTRACIÓN
# ============================================

# 1. SQL Injection Grave - UNION Attack
@app.route('/users/advanced')
def get_users_advanced():
    """VULNERABLE: SQL Injection con UNION para extraer información"""
    search = request.args.get('search', '')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE: Permite UNION attacks
    try:
        query = f"SELECT id, name, email FROM users WHERE name LIKE '%{search}%'"
        c.execute(query)
        users = c.fetchall()
    except Exception as e:
        users = [("Error", str(e), "")]
    finally:
        conn.close()
    
    return jsonify(users)

# 2. SQL Injection - Extracción de esquema de base de datos
@app.route('/admin/schema')
def get_schema():
    """VULNERABLE: Permite extraer esquema de la base de datos"""
    table = request.args.get('table', 'users')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE: Permite inyección para obtener schema
    try:
        query = f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'"
        c.execute(query)
        schema = c.fetchall()
    except Exception as e:
        schema = [("Error", str(e))]
    finally:
        conn.close()
    
    return jsonify(schema)

# 3. XSS Almacenado (Persistente)
@app.route('/comments', methods=['GET', 'POST'])
def comments():
    """VULNERABLE: XSS almacenado en comentarios"""
    if request.method == 'POST':
        user_id = request.form.get('user_id', '1')
        comment = request.form.get('comment', '')
        
        # VULNERABLE: Almacena sin sanitizar
        conn = sqlite3.connect('example.db')
        c = conn.cursor()
        c.execute("INSERT INTO comments (user_id, comment) VALUES (?, ?)", (user_id, comment))
        conn.commit()
        conn.close()
        
        return jsonify({"status": "Comment added"})
    else:
        # VULNERABLE: Renderiza sin sanitizar
        conn = sqlite3.connect('example.db')
        c = conn.cursor()
        c.execute("SELECT id, user_id, comment FROM comments")
        comments_list = c.fetchall()
        conn.close()
        
        return render_template('comments.html', comments=comments_list)

# 4. Path Traversal - Lectura de archivos
@app.route('/file/read')
def read_file():
    """VULNERABLE: Path Traversal permite leer archivos del sistema"""
    filename = request.args.get('filename', '')
    
    # VULNERABLE: No valida el path
    try:
        filepath = os.path.join('src', filename)
        with open(filepath, 'r') as f:
            content = f.read()
        return jsonify({"filename": filename, "content": content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 5. Command Injection
@app.route('/system/ping')
def ping_host():
    """VULNERABLE: Command Injection en ping"""
    host = request.args.get('host', 'localhost')
    
    # VULNERABLE: Ejecuta comando sin validar
    try:
        result = subprocess.check_output(['ping', '-c', '4', host], shell=False, text=True, timeout=5)
        return jsonify({"host": host, "result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 6. Insecure Direct Object Reference (IDOR)
@app.route('/user/profile')
def user_profile():
    """VULNERABLE: IDOR - Acceso a perfiles sin validación"""
    user_id = request.args.get('id', '1')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE: No valida si el usuario tiene permiso
    c.execute("SELECT id, name, email, password, role FROM users WHERE id = ?", (user_id,))
    user = c.fetchone()
    conn.close()
    
    if user:
        return jsonify({
            "id": user[0],
            "name": user[1],
            "email": user[2],
            "password": user[3],  # VULNERABLE: Expone password
            "role": user[4]
        })
    return jsonify({"error": "User not found"}), 404

# 7. Exposición de Información Sensible - Stack Traces
@app.route('/debug/error')
def debug_error():
    """VULNERABLE: Expone stack traces y información interna"""
    error_type = request.args.get('type', 'generic')
    
    # VULNERABLE: Expone información detallada del error
    try:
        if error_type == 'division':
            result = 1 / 0
        elif error_type == 'import':
            import nonexistent_module
        elif error_type == 'attribute':
            obj = None
            obj.nonexistent_method()
        else:
            raise Exception("Generic error for debugging")
    except Exception as e:
        # VULNERABLE: Expone stack trace completo
        import traceback
        return jsonify({
            "error": str(e),
            "type": type(e).__name__,
            "traceback": traceback.format_exc(),
            "file": __file__,
            "line": traceback.extract_tb(e.__traceback__)[-1].lineno
        }), 500

# 8. Autenticación Débil - Hardcoded Credentials
@app.route('/login')
def login():
    """VULNERABLE: Autenticación débil con credenciales hardcodeadas"""
    username = request.args.get('username', '')
    password = request.args.get('password', '')
    
    # VULNERABLE: Credenciales hardcodeadas y comparación insegura
    valid_users = {
        'admin': 'admin123',
        'user': 'password123',
        'test': 'test'
    }
    
    if username in valid_users and valid_users[username] == password:
        session['user'] = username
        session['authenticated'] = True
        return jsonify({
            "status": "success",
            "message": "Login successful",
            "user": username,
            "token": base64.b64encode(f"{username}:{password}".encode()).decode()
        })
    else:
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401

# 9. Deserialización Insegura
@app.route('/data/deserialize', methods=['POST'])
def deserialize_data():
    """VULNERABLE: Deserialización insegura de datos"""
    data = request.form.get('data', '')
    
    # VULNERABLE: Deserializa sin validar
    try:
        decoded = base64.b64decode(data)
        obj = pickle.loads(decoded)
        return jsonify({"status": "success", "data": str(obj)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 10. XXE (XML External Entity) - Básico
@app.route('/xml/parse', methods=['POST'])
def parse_xml():
    """VULNERABLE: XXE - Procesa XML sin restricciones"""
    xml_data = request.form.get('xml', '')
    
    # VULNERABLE: Procesa XML sin restricciones
    try:
        root = ET.fromstring(xml_data)
        result = {}
        for child in root:
            result[child.tag] = child.text
        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 11. SQL Injection - Blind Boolean-based
@app.route('/users/check')
def check_user():
    """VULNERABLE: Blind SQL Injection"""
    username = request.args.get('username', '')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE: Permite blind SQL injection
    try:
        query = f"SELECT COUNT(*) FROM users WHERE name = '{username}'"
        c.execute(query)
        count = c.fetchone()[0]
        exists = count > 0
    except Exception as e:
        exists = False
    finally:
        conn.close()
    
    return jsonify({"exists": exists})

# 12. Exposición de Variables de Entorno
@app.route('/config')
def get_config():
    """VULNERABLE: Expone configuración y variables de entorno"""
    return jsonify({
        "secret_key": app.config.get('SECRET_KEY'),
        "debug": app.debug,
        "environment": os.environ.get('FLASK_ENV', 'production'),
        "python_path": os.environ.get('PYTHONPATH', ''),
        "working_directory": os.getcwd(),
        "all_env_vars": dict(os.environ)  # VULNERABLE: Expone todas las variables
    })

# 13. CSRF - Sin protección
@app.route('/transfer', methods=['POST', 'GET'])
def transfer():
    """VULNERABLE: Sin protección CSRF"""
    if request.method == 'POST':
        amount = request.form.get('amount', '0')
        to_account = request.form.get('to', '')
        
        # VULNERABLE: No valida CSRF token
        return jsonify({
            "status": "success",
            "message": f"Transferred ${amount} to {to_account}",
            "amount": amount,
            "to": to_account
        })
    else:
        return render_template('transfer.html')

# ============================================
# VERSIONES SEGURAS (Para comparación)
# ============================================

@app.route('/users/advanced_safe')
def get_users_advanced_safe():
    """SEGURO: Búsqueda con parámetros preparados"""
    search = request.args.get('search', '')
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # SEGURO: Usa parámetros preparados
    c.execute("SELECT id, name, email FROM users WHERE name LIKE ?", (f'%{search}%',))
    users = c.fetchall()
    conn.close()
    
    return jsonify(users)

@app.route('/comments_safe', methods=['GET', 'POST'])
def comments_safe():
    """SEGURO: XSS prevenido con sanitización"""
    if request.method == 'POST':
        user_id = request.form.get('user_id', '1')
        comment = request.form.get('comment', '')
        
        # SEGURO: Sanitiza antes de almacenar
        safe_comment = html.escape(comment)
        
        conn = sqlite3.connect('example.db')
        c = conn.cursor()
        c.execute("INSERT INTO comments (user_id, comment) VALUES (?, ?)", (user_id, safe_comment))
        conn.commit()
        conn.close()
        
        return jsonify({"status": "Comment added safely"})
    else:
        conn = sqlite3.connect('example.db')
        c = conn.cursor()
        c.execute("SELECT id, user_id, comment FROM comments")
        comments_list = c.fetchall()
        conn.close()
        
        # SEGURO: Sanitiza al renderizar
        safe_comments = [(c[0], c[1], html.escape(c[2])) for c in comments_list]
        return render_template('comments.html', comments=safe_comments)

@app.route('/file/read_safe')
def read_file_safe():
    """SEGURO: Path Traversal prevenido"""
    filename = request.args.get('filename', '')
    
    # SEGURO: Valida y sanitiza el path
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({"error": "Invalid filename"}), 400
    
    allowed_files = ['style.css', 'index.html', 'search.html']
    if filename not in allowed_files:
        return jsonify({"error": "File not allowed"}), 403
    
    try:
        filepath = os.path.join('src', 'static', filename)
        if not os.path.abspath(filepath).startswith(os.path.abspath('src/static')):
            return jsonify({"error": "Path traversal detected"}), 403
        
        with open(filepath, 'r') as f:
            content = f.read()
        return jsonify({"filename": filename, "content": content})
    except Exception as e:
        return jsonify({"error": "File not found"}), 404

@app.route('/user/profile_safe')
def user_profile_safe():
    """SEGURO: IDOR prevenido con validación de permisos"""
    user_id = request.args.get('id', '1')
    current_user_id = session.get('user_id', None)
    
    # SEGURO: Valida permisos
    if not current_user_id or str(current_user_id) != str(user_id):
        return jsonify({"error": "Unauthorized access"}), 403
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    c.execute("SELECT id, name, email, role FROM users WHERE id = ?", (user_id,))
    user = c.fetchone()
    conn.close()
    
    if user:
        # SEGURO: No expone password
        return jsonify({
            "id": user[0],
            "name": user[1],
            "email": user[2],
            "role": user[3]
        })
    return jsonify({"error": "User not found"}), 404

def create_app():
    init_db()
    return app

if __name__ == '__main__':
    init_db()
    # En producción, usar: waitress o gunicorn
    app.run(host='0.0.0.0', port=5000, debug=False)  # debug=False para producción