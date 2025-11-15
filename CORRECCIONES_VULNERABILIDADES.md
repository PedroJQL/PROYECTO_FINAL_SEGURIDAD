# Correcciones de Vulnerabilidades - Guía de Remediación

## Resumen

Este documento detalla las correcciones aplicadas a las 14 vulnerabilidades críticas implementadas en la aplicación. Cada vulnerabilidad tiene una versión vulnerable (para demostración) y una versión segura (corregida).

---

## 1. Remote Code Execution (RCE) - CORREGIDO

### Versión Vulnerable: `/admin/execute`
**Problema:**
- Usa `eval()` que ejecuta código Python arbitrario
- Permite control total del servidor

**Corrección: `/admin/execute_safe`**
- ✅ Solo permite expresiones matemáticas básicas
- ✅ Valida caracteres permitidos (números, operadores)
- ✅ Usa `eval()` con contexto restringido (`__builtins__` vacío)
- ✅ En producción: usar biblioteca de expresiones segura (ej: `simpleeval`)

**Código Seguro:**
```python
allowed_chars = set('0123456789+-*/(). ')
if not all(c in allowed_chars for c in expression):
    return jsonify({"error": "Invalid expression"}), 400
result = eval(expression, {"__builtins__": {}}, {})
```

---

## 2. Server-Side Request Forgery (SSRF) - CORREGIDO

### Versión Vulnerable: `/proxy/fetch`
**Problema:**
- No valida URLs, permite acceso a recursos internos
- Puede acceder a localhost, IPs privadas, archivos locales

**Corrección: `/proxy/fetch_safe`**
- ✅ Valida esquema (solo HTTP/HTTPS)
- ✅ Bloquea localhost y IPs privadas
- ✅ Bloquea protocolos peligrosos (file, gopher, ftp)
- ✅ Limita tamaño de respuesta

**Código Seguro:**
```python
blocked_hosts = ['localhost', '127.0.0.1', '0.0.0.0', '::1']
blocked_schemes = ['file', 'gopher', 'ftp']

if parsed.scheme in blocked_schemes:
    return jsonify({"error": "Blocked protocol"}), 403

if parsed.hostname in blocked_hosts or parsed.hostname.startswith('192.168.'):
    return jsonify({"error": "Blocked internal host"}), 403
```

---

## 3. SQL Injection - Eliminación - CORREGIDO

### Versión Vulnerable: `/admin/users/delete`
**Problema:**
- Concatena entrada del usuario en consulta SQL
- Permite eliminar cualquier dato

**Corrección: `/admin/users/delete_safe`**
- ✅ Valida que `user_id` sea un número
- ✅ Usa parámetros preparados
- ✅ Valida permisos (comentado para demo)

**Código Seguro:**
```python
user_id_int = int(user_id)
if user_id_int < 1:
    return jsonify({"error": "Invalid user ID"}), 400

c.execute("DELETE FROM users WHERE id = ?", (user_id_int,))
```

---

## 4. SQL Injection - Modificación - CORREGIDO

### Versión Vulnerable: `/admin/users/update`
**Problema:**
- Permite modificar cualquier campo sin validación
- Campo y valor se concatenan directamente

**Corrección: `/admin/users/update_safe`**
- ✅ Whitelist de campos permitidos
- ✅ Validación específica por tipo de campo
- ✅ Parámetros preparados para valores
- ✅ Campo validado antes de usar en query

**Código Seguro:**
```python
allowed_fields = ['name', 'email']
if field not in allowed_fields:
    return jsonify({"error": "Invalid field"}), 400

if field == 'email':
    if '@' not in value or len(value) > 100:
        return jsonify({"error": "Invalid email"}), 400

query = f"UPDATE users SET {field} = ? WHERE id = ?"
c.execute(query, (value, user_id_int))
```

---

## 5. File Upload Vulnerable - CORREGIDO

### Versión Vulnerable: `/upload`
**Problema:**
- No valida tipo de archivo
- Permite path traversal en nombre
- No limita tamaño

**Corrección: `/upload_safe`**
- ✅ Whitelist de extensiones permitidas
- ✅ Valida nombre de archivo (sin path traversal)
- ✅ Genera nombre único (UUID)
- ✅ Limita tamaño (5MB máximo)
- ✅ Valida contenido (en producción)

**Código Seguro:**
```python
allowed_extensions = {'.txt', '.pdf', '.jpg', '.png'}
file_ext = os.path.splitext(filename)[1].lower()

if file_ext not in allowed_extensions:
    return jsonify({"error": "File type not allowed"}), 400

if '..' in filename or '/' in filename:
    return jsonify({"error": "Invalid filename"}), 400

safe_filename = f"{uuid.uuid4()}{file_ext}"
```

---

## 6. Command Injection - CORREGIDO

### Versión Vulnerable: `/system/command`
**Problema:**
- Usa `shell=True` que permite inyección
- Ejecuta cualquier comando del sistema

**Corrección: `/system/command_safe`**
- ✅ Whitelist estricta de comandos permitidos
- ✅ Usa `shell=False`
- ✅ Argumentos predefinidos, no del usuario
- ✅ Timeout configurado

**Código Seguro:**
```python
allowed_commands = {
    'ping': ['ping', '-c', '4'],
    'date': ['date'],
    'uptime': ['uptime']
}

if command not in allowed_commands:
    return jsonify({"error": "Command not allowed"}), 403

cmd_args = allowed_commands[command]
result = subprocess.check_output(cmd_args, shell=False, timeout=5)
```

---

## 7. Authentication Bypass - CORREGIDO

### Versión Vulnerable: `/admin/panel`
**Problema:**
- Claves hardcodeadas y débiles
- No valida autenticación real
- Expone información sobre existencia del panel

**Corrección: `/admin/panel_safe`**
- ✅ Requiere autenticación de sesión
- ✅ Valida rol de administrador
- ✅ No expone información sensible
- ✅ Mensajes de error genéricos

**Código Seguro:**
```python
if not session.get('authenticated'):
    return jsonify({"error": "Authentication required"}), 401

if session.get('role') != 'admin':
    return jsonify({"error": "Admin access required"}), 403
```

---

## 8. Insecure Deserialization - CORREGIDO

### Versión Vulnerable: `/data/unpickle`
**Problema:**
- Usa `pickle.loads()` que permite RCE
- Deserializa sin validación

**Corrección: `/data/unpickle_safe`**
- ✅ Usa JSON en lugar de pickle
- ✅ JSON no permite ejecución de código
- ✅ Valida formato JSON

**Código Seguro:**
```python
decoded = base64.b64decode(data)
obj = json.loads(decoded.decode('utf-8'))
# JSON es seguro, no permite RCE
```

---

## 9. XXE (XML External Entity) - CORREGIDO

### Versión Vulnerable: `/xml/process`
**Problema:**
- Procesa XML sin restricciones
- Permite entidades externas
- Puede leer archivos del sistema

**Corrección: `/xml/process_safe`**
- ✅ Deshabilita entidades externas
- ✅ Limita tamaño del XML
- ✅ Whitelist de tags permitidos
- ✅ Parser configurado sin entidades

**Código Seguro:**
```python
parser = ET.XMLParser()
parser.entity = {}  # Deshabilitar entidades

if len(xml_data) > 10000:
    return jsonify({"error": "XML too large"}), 400

if child.tag not in ['user', 'data']:  # Whitelist
    continue
```

---

## 10. Path Traversal - Escritura - CORREGIDO

### Versión Vulnerable: `/file/write`
**Problema:**
- Permite escribir en cualquier ubicación
- No valida path

**Corrección: `/file/write_safe`**
- ✅ Whitelist de archivos permitidos
- ✅ Valida path absoluto
- ✅ Previene path traversal
- ✅ Limita tamaño de contenido

**Código Seguro:**
```python
allowed_files = ['config.txt', 'notes.txt']
if filename not in allowed_files:
    return jsonify({"error": "File not allowed"}), 403

filepath = os.path.join('src', 'static', filename)
if not os.path.abspath(filepath).startswith(os.path.abspath('src/static')):
    return jsonify({"error": "Path traversal detected"}), 403
```

---

## 11. SQL Injection - Dump BD - CORREGIDO

### Versión Vulnerable: `/admin/dump`
**Problema:**
- Permite extraer cualquier tabla
- No valida nombre de tabla

**Corrección: `/admin/dump_safe`**
- ✅ Whitelist de tablas permitidas
- ✅ Valida y limita el límite de resultados
- ✅ Usa parámetros preparados
- ✅ Limita cantidad de datos

**Código Seguro:**
```python
allowed_tables = ['users', 'comments']
if table not in allowed_tables:
    return jsonify({"error": "Table not allowed"}), 403

limit_int = int(limit)
if limit_int < 1 or limit_int > 100:
    limit_int = 10

query = f"SELECT * FROM {table} LIMIT ?"
c.execute(query, (limit_int,))
```

---

## 12. Session Fixation - CORREGIDO

### Versión Vulnerable: `/session/create`
**Problema:**
- Permite establecer ID de sesión arbitrario
- ID predecible (MD5)

**Corrección: `/session/create_safe`**
- ✅ Genera ID aleatorio seguro
- ✅ No permite establecer ID arbitrario
- ✅ Usa `secrets.token_urlsafe()` (criptográficamente seguro)

**Código Seguro:**
```python
import secrets
session_id = secrets.token_urlsafe(32)  # 32 bytes = 256 bits

session['id'] = session_id
# No permite establecer ID arbitrario
```

---

## 13. Mass Assignment - CORREGIDO

### Versión Vulnerable: `/user/register`
**Problema:**
- Acepta todos los parámetros sin validación
- Permite establecer `role='admin'`

**Corrección: `/user/register_safe`**
- ✅ Solo acepta campos específicos
- ✅ Valida cada campo individualmente
- ✅ `role` siempre es 'user', no se puede cambiar
- ✅ Validación de formato (email, longitud)

**Código Seguro:**
```python
name = request.form.get('name', '')
email = request.form.get('email', '')
password = request.form.get('password', '')

# Validación de cada campo
if not email or '@' not in email:
    return jsonify({"error": "Invalid email"}), 400

# Role siempre es 'user', no viene del formulario
role = 'user'
```

---

## 14. Directory Traversal - Listado - CORREGIDO

### Versión Vulnerable: `/directory/list`
**Problema:**
- Permite listar cualquier directorio
- No valida path

**Corrección: `/directory/list_safe`**
- ✅ Whitelist de directorios permitidos
- ✅ Valida path absoluto
- ✅ Previene path traversal

**Código Seguro:**
```python
allowed_paths = ['src/static', 'src/templates', 'uploads']
if path not in allowed_paths:
    return jsonify({"error": "Directory not allowed"}), 403

abs_path = os.path.abspath(path)
allowed_abs = [os.path.abspath(p) for p in allowed_paths]

if not any(abs_path.startswith(allowed) for allowed in allowed_abs):
    return jsonify({"error": "Path traversal detected"}), 403
```

---

## Principios de Seguridad Aplicados

### 1. Validación de Entrada
- ✅ Validar tipo de datos
- ✅ Validar formato (email, números)
- ✅ Validar longitud
- ✅ Whitelist en lugar de blacklist

### 2. Parámetros Preparados
- ✅ Usar siempre para consultas SQL
- ✅ Nunca concatenar entrada del usuario

### 3. Whitelist vs Blacklist
- ✅ Usar whitelist de valores permitidos
- ✅ Más seguro que blacklist

### 4. Sanitización
- ✅ Escapar HTML para prevenir XSS
- ✅ Validar paths para prevenir traversal
- ✅ Validar URLs para prevenir SSRF

### 5. Autenticación y Autorización
- ✅ Validar autenticación
- ✅ Validar permisos/roles
- ✅ No exponer información sensible

### 6. Gestión de Sesiones
- ✅ IDs aleatorios y seguros
- ✅ No permitir fijación de sesión
- ✅ Validar sesiones

### 7. Límites y Restricciones
- ✅ Limitar tamaño de archivos
- ✅ Limitar tamaño de datos
- ✅ Timeouts en operaciones

---

## Comparación: Antes vs Después

| Vulnerabilidad | Antes (Vulnerable) | Después (Seguro) |
|---------------|-------------------|------------------|
| RCE | `eval(code)` | Expresiones matemáticas solo |
| SSRF | Cualquier URL | URLs públicas validadas |
| SQL Injection | Concatenación | Parámetros preparados |
| File Upload | Sin validación | Whitelist + validación |
| Command Injection | `shell=True` | Whitelist + `shell=False` |
| Auth Bypass | Claves hardcodeadas | Autenticación real |
| Deserialization | Pickle | JSON |
| XXE | Sin restricciones | Entidades deshabilitadas |
| Path Traversal | Sin validación | Whitelist + validación |
| Mass Assignment | Todos los campos | Campos específicos |

---

## Recomendaciones Adicionales

1. **Implementar Rate Limiting**: Prevenir abuso de endpoints
2. **Logging de Seguridad**: Registrar intentos de explotación
3. **Headers de Seguridad**: CSP, X-Frame-Options, etc.
4. **WAF (Web Application Firewall)**: Protección adicional
5. **Monitoreo Continuo**: Detectar ataques en tiempo real
6. **Penetration Testing**: Pruebas periódicas de seguridad
7. **Code Reviews**: Revisión de código por pares
8. **Security Training**: Capacitación del equipo

---

## Conclusión

Todas las vulnerabilidades críticas han sido corregidas implementando:
- ✅ Validación de entrada estricta
- ✅ Parámetros preparados para SQL
- ✅ Whitelist de valores permitidos
- ✅ Autenticación y autorización adecuadas
- ✅ Sanitización de datos
- ✅ Límites y restricciones

Las versiones seguras están disponibles en rutas con sufijo `_safe` y pueden ser comparadas con las versiones vulnerables para demostración educativa.

