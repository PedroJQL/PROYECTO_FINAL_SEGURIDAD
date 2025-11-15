from flask import Flask, render_template, request, jsonify, session, make_response, send_file
import sqlite3
import html
import os
import atexit
import subprocess
import pickle
import base64
import xml.etree.ElementTree as ET
import urllib.request
import urllib.parse
import shutil
from functools import wraps
import tempfile
import hashlib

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

# ============================================
# VULNERABILIDADES CRÍTICAS (CRÍTICAS)
# ============================================

# 1. Remote Code Execution (RCE) - CRÍTICO
@app.route('/admin/execute', methods=['POST', 'GET'])
def execute_code():
    """CRÍTICO: RCE - Ejecuta código Python arbitrario"""
    if request.method == 'POST':
        code = request.form.get('code', '')
        
        # CRÍTICO: Ejecuta código Python sin validación
        try:
            result = eval(code)  # VULNERABLE: eval() ejecuta código arbitrario
            return jsonify({"status": "success", "result": str(result)})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    else:
        return render_template('execute.html')

# 2. Server-Side Request Forgery (SSRF) - CRÍTICO
@app.route('/proxy/fetch')
def proxy_fetch():
    """CRÍTICO: SSRF - Hace requests a URLs arbitrarias"""
    url = request.args.get('url', '')
    
    # CRÍTICO: No valida la URL, permite acceso a recursos internos
    try:
        response = urllib.request.urlopen(url, timeout=5)
        content = response.read().decode('utf-8', errors='ignore')
        return jsonify({
            "url": url,
            "status": response.getcode(),
            "content": content[:1000]  # Primeros 1000 caracteres
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 3. SQL Injection CRÍTICA - Modificación/Eliminación de datos
@app.route('/admin/users/delete', methods=['POST', 'GET'])
def delete_user():
    """CRÍTICO: SQL Injection que permite eliminar usuarios"""
    if request.method == 'POST':
        user_id = request.form.get('user_id', '')
        conn = sqlite3.connect('example.db')
        c = conn.cursor()
        
        # CRÍTICO: Permite inyección SQL para eliminar datos
        try:
            query = f"DELETE FROM users WHERE id = {user_id}"
            c.execute(query)
            conn.commit()
            deleted = c.rowcount
        except Exception as e:
            deleted = 0
            error = str(e)
        finally:
            conn.close()
        
        return jsonify({"status": "success", "deleted": deleted})
    else:
        return render_template('delete_user.html')

# 4. SQL Injection CRÍTICA - Modificación de datos
@app.route('/admin/users/update', methods=['POST'])
def update_user():
    """CRÍTICO: SQL Injection que permite modificar cualquier dato"""
    user_id = request.form.get('user_id', '')
    field = request.form.get('field', 'name')
    value = request.form.get('value', '')
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # CRÍTICO: Permite modificar cualquier campo sin validación
    try:
        query = f"UPDATE users SET {field} = '{value}' WHERE id = {user_id}"
        c.execute(query)
        conn.commit()
        updated = c.rowcount
    except Exception as e:
        updated = 0
        error = str(e)
    finally:
        conn.close()
    
    return jsonify({"status": "success", "updated": updated})

# 5. File Upload Vulnerable - CRÍTICO
@app.route('/upload', methods=['POST', 'GET'])
def upload_file():
    """CRÍTICO: File Upload sin validación - Permite subir archivos peligrosos"""
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # CRÍTICO: No valida tipo de archivo, extensión, o contenido
        filename = file.filename
        upload_path = os.path.join('uploads', filename)
        
        # Crear directorio si no existe
        os.makedirs('uploads', exist_ok=True)
        
        file.save(upload_path)
        
        return jsonify({
            "status": "success",
            "filename": filename,
            "path": upload_path,
            "message": "File uploaded successfully"
        })
    else:
        return render_template('upload.html')

# 6. Command Injection CRÍTICA - Ejecución de comandos del sistema
@app.route('/system/command', methods=['POST', 'GET'])
def system_command():
    """CRÍTICO: Command Injection - Ejecuta comandos del sistema"""
    if request.method == 'POST':
        command = request.form.get('command', '')
        
        # CRÍTICO: Ejecuta comandos del sistema sin validación
        try:
            # VULNERABLE: Usa shell=True que permite inyección
            result = subprocess.check_output(command, shell=True, text=True, timeout=10)
            return jsonify({"status": "success", "command": command, "output": result})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    else:
        return render_template('command.html')

# 7. Authentication Bypass - CRÍTICO
@app.route('/admin/panel')
def admin_panel():
    """CRÍTICO: Bypass de autenticación - Acceso sin validación"""
    # CRÍTICO: No valida autenticación ni autorización
    admin_key = request.args.get('key', '')
    
    # VULNERABLE: Clave hardcodeada y débil
    if admin_key == 'admin123' or admin_key == 'secret' or admin_key == 'password':
        return jsonify({
            "status": "authorized",
            "message": "Welcome to admin panel",
            "admin_functions": [
                "delete_users",
                "modify_database",
                "execute_commands",
                "view_all_data"
            ],
            "secret_token": "ADMIN_SECRET_TOKEN_12345"
        })
    else:
        # CRÍTICO: Expone información sobre la existencia del panel
        return jsonify({"status": "unauthorized", "hint": "Try common passwords"}), 401

# 8. Insecure Deserialization CRÍTICA - Pickle RCE
@app.route('/data/unpickle', methods=['POST'])
def unpickle_data():
    """CRÍTICO: Deserialización insegura - Permite RCE mediante pickle"""
    data = request.form.get('data', '')
    
    # CRÍTICO: Deserializa pickle sin validación - Permite RCE
    try:
        decoded = base64.b64decode(data)
        # VULNERABLE: pickle.loads puede ejecutar código arbitrario
        obj = pickle.loads(decoded)
        return jsonify({"status": "success", "data": str(obj)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 9. XXE CRÍTICO - XML External Entity avanzado
@app.route('/xml/process', methods=['POST'])
def process_xml():
    """CRÍTICO: XXE avanzado - Permite leer archivos del sistema"""
    xml_data = request.form.get('xml', '')
    
    # CRÍTICO: Procesa XML sin restricciones, permite entidades externas
    try:
        # VULNERABLE: ET.fromstring no previene XXE por defecto
        parser = ET.XMLParser()
        root = ET.fromstring(xml_data, parser=parser)
        result = {}
        for child in root:
            result[child.tag] = child.text
        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 10. Path Traversal CRÍTICO - Escritura de archivos
@app.route('/file/write', methods=['POST', 'GET'])
def write_file():
    """CRÍTICO: Path Traversal - Permite escribir archivos en cualquier ubicación"""
    if request.method == 'POST':
        filename = request.form.get('filename', '')
        content = request.form.get('content', '')
        
        # CRÍTICO: No valida el path, permite escribir en cualquier ubicación
        try:
            filepath = os.path.join('src', filename)
            with open(filepath, 'w') as f:
                f.write(content)
            return jsonify({
                "status": "success",
                "filename": filename,
                "path": filepath,
                "message": "File written successfully"
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return render_template('write_file.html')

# 11. SQL Injection CRÍTICA - Extracción completa de base de datos
@app.route('/admin/dump')
def dump_database():
    """CRÍTICO: SQL Injection - Permite extraer toda la base de datos"""
    table = request.args.get('table', 'users')
    limit = request.args.get('limit', '100')
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # CRÍTICO: Permite inyección SQL para extraer cualquier tabla
    try:
        query = f"SELECT * FROM {table} LIMIT {limit}"
        c.execute(query)
        rows = c.fetchall()
        
        # Obtener nombres de columnas
        c.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in c.fetchall()]
        
        result = []
        for row in rows:
            result.append(dict(zip(columns, row)))
    except Exception as e:
        result = {"error": str(e)}
    finally:
        conn.close()
    
    return jsonify({"table": table, "data": result})

# 12. Session Fixation / Weak Session Management
@app.route('/session/create')
def create_session():
    """CRÍTICO: Session Fixation - Permite fijar ID de sesión"""
    session_id = request.args.get('session_id', '')
    
    # CRÍTICO: Permite establecer ID de sesión arbitrario
    if session_id:
        session['id'] = session_id
        session['user'] = 'admin'
        session['authenticated'] = True
    else:
        # VULNERABLE: Genera ID de sesión predecible
        session['id'] = hashlib.md5(b'admin').hexdigest()
        session['user'] = 'admin'
        session['authenticated'] = True
    
    return jsonify({
        "status": "success",
        "session_id": session.get('id'),
        "user": session.get('user'),
        "authenticated": session.get('authenticated')
    })

# 13. Mass Assignment / Parameter Pollution
@app.route('/user/register', methods=['POST'])
def register_user():
    """CRÍTICO: Mass Assignment - Permite establecer campos privilegiados"""
    # CRÍTICO: Acepta todos los parámetros sin validación
    user_data = request.form.to_dict()
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # VULNERABLE: Inserta todos los campos sin validar
    name = user_data.get('name', '')
    email = user_data.get('email', '')
    password = user_data.get('password', '')
    role = user_data.get('role', 'user')  # CRÍTICO: Permite establecer role='admin'
    
    try:
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                 (name, email, password, role))
        conn.commit()
        user_id = c.lastrowid
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()
    
    return jsonify({
        "status": "success",
        "user_id": user_id,
        "user": {"name": name, "email": email, "role": role}
    })

# 14. Directory Traversal CRÍTICO - Listado de directorios
@app.route('/directory/list')
def list_directory():
    """CRÍTICO: Directory Traversal - Lista contenido de directorios"""
    path = request.args.get('path', '.')
    
    # CRÍTICO: No valida el path, permite listar cualquier directorio
    try:
        files = []
        directories = []
        
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                directories.append(item)
            else:
                files.append(item)
        
        return jsonify({
            "path": path,
            "directories": directories,
            "files": files
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================
# VERSIONES SEGURAS DE VULNERABILIDADES CRÍTICAS
# ============================================

# 1. RCE SEGURO - No permite ejecución de código
@app.route('/admin/execute_safe', methods=['POST', 'GET'])
def execute_code_safe():
    """SEGURO: No permite ejecución de código arbitrario"""
    if request.method == 'POST':
        expression = request.form.get('expression', '')
        
        # SEGURO: Solo permite expresiones matemáticas simples, no código Python
        # En producción, usar una biblioteca de expresiones segura
        allowed_chars = set('0123456789+-*/(). ')
        if not all(c in allowed_chars for c in expression):
            return jsonify({"error": "Invalid expression. Only basic math allowed."}), 400
        
        try:
            # SEGURO: Evalúa solo expresiones matemáticas, no código Python
            result = eval(expression, {"__builtins__": {}}, {})
            return jsonify({"status": "success", "result": str(result)})
        except Exception as e:
            return jsonify({"status": "error", "message": "Invalid expression"}), 400
    else:
        return jsonify({"message": "Safe expression evaluator. Only basic math allowed."})

# 2. SSRF SEGURO - Valida URLs
@app.route('/proxy/fetch_safe')
def proxy_fetch_safe():
    """SEGURO: SSRF prevenido con validación de URLs"""
    url = request.args.get('url', '')
    
    # SEGURO: Valida que la URL sea pública y no interna
    parsed = urllib.parse.urlparse(url)
    
    # Bloquear localhost, IPs privadas, y protocolos peligrosos
    blocked_hosts = ['localhost', '127.0.0.1', '0.0.0.0', '::1']
    blocked_schemes = ['file', 'gopher', 'ftp']
    
    if parsed.scheme in blocked_schemes:
        return jsonify({"error": "Blocked protocol"}), 403
    
    if parsed.hostname in blocked_hosts or parsed.hostname.startswith('192.168.') or parsed.hostname.startswith('10.') or parsed.hostname.startswith('172.'):
        return jsonify({"error": "Blocked internal host"}), 403
    
    # Solo permitir HTTP/HTTPS
    if parsed.scheme not in ['http', 'https']:
        return jsonify({"error": "Only HTTP/HTTPS allowed"}), 403
    
    try:
        response = urllib.request.urlopen(url, timeout=5)
        content = response.read().decode('utf-8', errors='ignore')
        return jsonify({
            "url": url,
            "status": response.getcode(),
            "content": content[:500]  # Limitar contenido
        })
    except Exception as e:
        return jsonify({"error": "Failed to fetch URL"}), 500

# 3. SQL Injection SEGURO - Eliminación con validación
@app.route('/admin/users/delete_safe', methods=['POST'])
def delete_user_safe():
    """SEGURO: Eliminación con validación y parámetros preparados"""
    user_id = request.form.get('user_id', '')
    
    # SEGURO: Validar que user_id sea un número
    try:
        user_id_int = int(user_id)
        if user_id_int < 1:
            return jsonify({"error": "Invalid user ID"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "User ID must be a number"}), 400
    
    # SEGURO: Validar permisos (en producción, verificar autenticación)
    # if not is_admin(session):
    #     return jsonify({"error": "Unauthorized"}), 403
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # SEGURO: Usa parámetros preparados
    c.execute("DELETE FROM users WHERE id = ?", (user_id_int,))
    conn.commit()
    deleted = c.rowcount
    conn.close()
    
    return jsonify({"status": "success", "deleted": deleted})

# 4. SQL Injection SEGURO - Modificación con validación
@app.route('/admin/users/update_safe', methods=['POST'])
def update_user_safe():
    """SEGURO: Modificación con validación estricta"""
    user_id = request.form.get('user_id', '')
    field = request.form.get('field', '')
    value = request.form.get('value', '')
    
    # SEGURO: Validar user_id
    try:
        user_id_int = int(user_id)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid user ID"}), 400
    
    # SEGURO: Whitelist de campos permitidos
    allowed_fields = ['name', 'email']
    if field not in allowed_fields:
        return jsonify({"error": "Invalid field"}), 400
    
    # SEGURO: Validar y sanitizar valor
    if field == 'email':
        if '@' not in value or len(value) > 100:
            return jsonify({"error": "Invalid email"}), 400
    elif field == 'name':
        if len(value) > 50 or not value.strip():
            return jsonify({"error": "Invalid name"}), 400
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # SEGURO: Usa parámetros preparados con campo validado
    query = f"UPDATE users SET {field} = ? WHERE id = ?"
    c.execute(query, (value, user_id_int))
    conn.commit()
    updated = c.rowcount
    conn.close()
    
    return jsonify({"status": "success", "updated": updated})

# 5. File Upload SEGURO - Con validación
@app.route('/upload_safe', methods=['POST', 'GET'])
def upload_file_safe():
    """SEGURO: File Upload con validación estricta"""
    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        # SEGURO: Validar extensión
        allowed_extensions = {'.txt', '.pdf', '.jpg', '.png'}
        filename = file.filename
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            return jsonify({"error": "File type not allowed"}), 400
        
        # SEGURO: Validar nombre de archivo (sin path traversal)
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({"error": "Invalid filename"}), 400
        
        # SEGURO: Generar nombre único
        import uuid
        safe_filename = f"{uuid.uuid4()}{file_ext}"
        upload_path = os.path.join('uploads', safe_filename)
        
        os.makedirs('uploads', exist_ok=True)
        
        # SEGURO: Validar tamaño (max 5MB)
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > 5 * 1024 * 1024:  # 5MB
            return jsonify({"error": "File too large"}), 400
        
        file.save(upload_path)
        
        return jsonify({
            "status": "success",
            "filename": safe_filename,
            "message": "File uploaded successfully"
        })
    else:
        return jsonify({"message": "Safe file upload. Allowed: .txt, .pdf, .jpg, .png (max 5MB)"})

# 6. Command Injection SEGURO - Sin shell
@app.route('/system/command_safe', methods=['POST'])
def system_command_safe():
    """SEGURO: Comandos con whitelist estricta"""
    command = request.form.get('command', '')
    
    # SEGURO: Whitelist de comandos permitidos
    allowed_commands = {
        'ping': ['ping', '-c', '4'],
        'date': ['date'],
        'uptime': ['uptime']
    }
    
    if command not in allowed_commands:
        return jsonify({"error": "Command not allowed"}), 403
    
    # SEGURO: Ejecuta solo comandos de la whitelist, sin shell
    try:
        cmd_args = allowed_commands[command]
        result = subprocess.check_output(cmd_args, shell=False, text=True, timeout=5)
        return jsonify({"status": "success", "command": command, "output": result})
    except Exception as e:
        return jsonify({"status": "error", "message": "Command failed"}), 500

# 7. Authentication SEGURO - Con validación adecuada
@app.route('/admin/panel_safe')
def admin_panel_safe():
    """SEGURO: Autenticación con validación adecuada"""
    # SEGURO: Requiere autenticación real
    if not session.get('authenticated'):
        return jsonify({"error": "Authentication required"}), 401
    
    # SEGURO: Verificar que el usuario sea admin
    if session.get('role') != 'admin':
        return jsonify({"error": "Admin access required"}), 403
    
    # SEGURO: No expone información sensible
    return jsonify({
        "status": "authorized",
        "message": "Welcome to admin panel",
        "admin_functions": [
            "view_reports",
            "manage_users"
        ]
        # No expone tokens o secretos
    })

# 8. Deserialización SEGURO - Sin pickle
@app.route('/data/unpickle_safe', methods=['POST'])
def unpickle_data_safe():
    """SEGURO: Deserialización usando JSON en lugar de pickle"""
    data = request.form.get('data', '')
    
    # SEGURO: Usa JSON en lugar de pickle (no permite RCE)
    try:
        import json
        decoded = base64.b64decode(data)
        obj = json.loads(decoded.decode('utf-8'))
        return jsonify({"status": "success", "data": obj})
    except Exception as e:
        return jsonify({"error": "Invalid JSON data"}), 400

# 9. XXE SEGURO - Con restricciones
@app.route('/xml/process_safe', methods=['POST'])
def process_xml_safe():
    """SEGURO: Procesa XML con restricciones para prevenir XXE"""
    xml_data = request.form.get('xml', '')
    
    # SEGURO: Configurar parser sin entidades externas
    try:
        # Crear parser que no procesa entidades externas
        parser = ET.XMLParser()
        parser.entity = {}  # Deshabilitar entidades
        
        # Limitar tamaño del XML
        if len(xml_data) > 10000:
            return jsonify({"error": "XML too large"}), 400
        
        root = ET.fromstring(xml_data, parser=parser)
        result = {}
        for child in root:
            if child.tag not in ['user', 'data']:  # Whitelist de tags
                continue
            result[child.tag] = child.text
        return jsonify({"status": "success", "data": result})
    except Exception as e:
        return jsonify({"error": "Invalid XML"}), 400

# 10. Path Traversal SEGURO - Escritura con validación
@app.route('/file/write_safe', methods=['POST'])
def write_file_safe():
    """SEGURO: Escritura de archivos con validación estricta"""
    filename = request.form.get('filename', '')
    content = request.form.get('content', '')
    
    # SEGURO: Whitelist de archivos permitidos
    allowed_files = ['config.txt', 'notes.txt']
    
    if filename not in allowed_files:
        return jsonify({"error": "File not allowed"}), 403
    
    # SEGURO: Validar que no haya path traversal
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({"error": "Invalid filename"}), 400
    
    # SEGURO: Validar path absoluto
    filepath = os.path.join('src', 'static', filename)
    if not os.path.abspath(filepath).startswith(os.path.abspath('src/static')):
        return jsonify({"error": "Path traversal detected"}), 403
    
    # SEGURO: Limitar tamaño de contenido
    if len(content) > 10000:
        return jsonify({"error": "Content too large"}), 400
    
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        return jsonify({
            "status": "success",
            "filename": filename,
            "message": "File written successfully"
        })
    except Exception as e:
        return jsonify({"error": "Failed to write file"}), 500

# 11. SQL Injection SEGURO - Dump con validación
@app.route('/admin/dump_safe')
def dump_database_safe():
    """SEGURO: Dump de base de datos con validación"""
    table = request.args.get('table', 'users')
    limit = request.args.get('limit', '10')
    
    # SEGURO: Whitelist de tablas permitidas
    allowed_tables = ['users', 'comments']
    
    if table not in allowed_tables:
        return jsonify({"error": "Table not allowed"}), 403
    
    # SEGURO: Validar y limitar el límite
    try:
        limit_int = int(limit)
        if limit_int < 1 or limit_int > 100:
            limit_int = 10
    except (ValueError, TypeError):
        limit_int = 10
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    # SEGURO: Usa parámetros preparados con tabla validada
    try:
        query = f"SELECT * FROM {table} LIMIT ?"
        c.execute(query, (limit_int,))
        rows = c.fetchall()
        
        # Obtener nombres de columnas de forma segura
        c.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in c.fetchall()]
        
        result = []
        for row in rows:
            result.append(dict(zip(columns, row)))
    except Exception as e:
        return jsonify({"error": "Failed to query table"}), 500
    finally:
        conn.close()
    
    return jsonify({"table": table, "data": result, "limit": limit_int})

# 12. Session Management SEGURO
@app.route('/session/create_safe')
def create_session_safe():
    """SEGURO: Creación de sesión con ID aleatorio seguro"""
    # SEGURO: Genera ID de sesión aleatorio y seguro
    import secrets
    session_id = secrets.token_urlsafe(32)
    
    # SEGURO: No permite establecer ID arbitrario
    session['id'] = session_id
    session['user'] = 'user'
    session['authenticated'] = True
    session['created_at'] = str(os.urandom(16).hex())
    
    return jsonify({
        "status": "success",
        "session_id": session_id,
        "message": "Session created"
    })

# 13. Mass Assignment SEGURO - Con whitelist
@app.route('/user/register_safe', methods=['POST'])
def register_user_safe():
    """SEGURO: Registro con whitelist de campos"""
    # SEGURO: Solo acepta campos permitidos
    name = request.form.get('name', '')
    email = request.form.get('email', '')
    password = request.form.get('password', '')
    
    # SEGURO: Validación de entrada
    if not name or len(name) > 50:
        return jsonify({"error": "Invalid name"}), 400
    
    if not email or '@' not in email or len(email) > 100:
        return jsonify({"error": "Invalid email"}), 400
    
    if not password or len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    
    # SEGURO: Role siempre es 'user', no se puede cambiar
    role = 'user'
    
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    
    try:
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                 (name, email, password, role))
        conn.commit()
        user_id = c.lastrowid
    except Exception as e:
        return jsonify({"error": "Registration failed"}), 500
    finally:
        conn.close()
    
    return jsonify({
        "status": "success",
        "user_id": user_id,
        "user": {"name": name, "email": email, "role": role}
    })

# 14. Directory Listing SEGURO - Con restricciones
@app.route('/directory/list_safe')
def list_directory_safe():
    """SEGURO: Listado de directorios con restricciones"""
    path = request.args.get('path', 'src/static')
    
    # SEGURO: Whitelist de directorios permitidos
    allowed_paths = ['src/static', 'src/templates', 'uploads']
    
    # SEGURO: Validar que el path esté en la whitelist
    if path not in allowed_paths:
        return jsonify({"error": "Directory not allowed"}), 403
    
    # SEGURO: Validar path absoluto
    abs_path = os.path.abspath(path)
    allowed_abs = [os.path.abspath(p) for p in allowed_paths]
    
    if not any(abs_path.startswith(allowed) for allowed in allowed_abs):
        return jsonify({"error": "Path traversal detected"}), 403
    
    try:
        files = []
        directories = []
        
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            if os.path.isdir(item_path):
                directories.append(item)
            else:
                files.append(item)
        
        return jsonify({
            "path": path,
            "directories": directories,
            "files": files
        })
    except Exception as e:
        return jsonify({"error": "Failed to list directory"}), 500

def create_app():
    init_db()
    return app

if __name__ == '__main__':
    init_db()
    # En producción, usar: waitress o gunicorn
    app.run(host='0.0.0.0', port=5000, debug=False)  # debug=False para producción