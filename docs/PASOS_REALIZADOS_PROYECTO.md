# Pasos Realizados en el Proyecto - Resumen para el Informe

## FASE 1: CONFIGURACIÓN INICIAL

### Paso 1: Creación de la Estructura del Proyecto
**Descripción:** Se creó la estructura de directorios para organizar el proyecto Flask.

**Archivos creados:**
- `src/` - Código fuente de la aplicación
- `tests/` - Pruebas unitarias
- `reports/` - Reportes de seguridad (generados por CI/CD)
- `src/templates/` - Plantillas HTML
- `src/static/` - Archivos estáticos (CSS)

**Captura necesaria:** Estructura de directorios en el explorador de archivos

---

### Paso 2: Configuración de Dependencias
**Descripción:** Se creó el archivo `requirements.txt` con todas las dependencias necesarias.

**Dependencias principales:**
- Flask 2.3.3
- Werkzeug 2.3.7
- pytest 7.4.0
- pytest-flask 1.2.0

**Comando ejecutado:**
```bash
pip install -r requirements.txt
```

**Captura necesaria:** 
- Contenido de `requirements.txt`
- Terminal ejecutando `pip install`

---

## FASE 2: DESARROLLO DE LA APLICACIÓN

### Paso 3: Desarrollo de la Aplicación Flask
**Descripción:** Se desarrolló la aplicación Flask con endpoints para demostrar vulnerabilidades y sus soluciones.

**Endpoints implementados:**

1. **`/`** - Página principal
   - Renderiza `index.html`
   - Muestra funcionalidades disponibles

2. **`/search`** - Búsqueda vulnerable (XSS)
   - **Vulnerable:** Renderiza entrada del usuario sin sanitizar
   - **Propósito:** Demostrar vulnerabilidad XSS

3. **`/search_safe`** - Búsqueda segura
   - **Seguro:** Usa `html.escape()` para sanitizar entrada
   - **Protección:** Previene XSS

4. **`/users`** - Consulta de usuarios vulnerable (SQL Injection)
   - **Vulnerable:** Concatena entrada en consulta SQL
   - **Propósito:** Demostrar SQL Injection

5. **`/users_safe`** - Consulta de usuarios segura
   - **Seguro:** Usa consultas parametrizadas
   - **Protección:** Previene SQL Injection

6. **`/api/data`** - Endpoint de API
   - Retorna JSON con datos de ejemplo

7. **`/health`** - Endpoint de salud
   - Para monitoreo y verificación de estado

**Captura necesaria:**
- Código completo de `app.py`
- Comparación lado a lado de código vulnerable vs seguro

---

### Paso 4: Creación de Plantillas HTML
**Descripción:** Se crearon plantillas HTML para la interfaz de usuario.

**Plantillas creadas:**
- `index.html` - Página principal
- `search.html` - Página de resultados de búsqueda

**Captura necesaria:**
- Código de las plantillas HTML

---

### Paso 5: Pruebas Locales
**Descripción:** Se probó la aplicación localmente antes de configurar CI/CD.

**Comandos ejecutados:**
```bash
python src/app.py
```

**Verificaciones realizadas:**
- Aplicación inicia correctamente
- Endpoints responden correctamente
- Base de datos se inicializa

**Captura necesaria:**
- Terminal ejecutando la aplicación
- Navegador mostrando la aplicación funcionando
- Respuesta del endpoint `/health`

---

## FASE 3: CONFIGURACIÓN DE CI/CD

### Paso 6: Creación del Archivo .gitlab-ci.yml
**Descripción:** Se configuró el pipeline de CI/CD en GitLab.

**Stages configurados:**
1. **test** - Pruebas unitarias
2. **build** - Construcción de la aplicación
3. **security** - Análisis de seguridad
4. **deploy** - Despliegue (manual)

**Jobs configurados:**

#### Job 1: `unit_tests`
- **Stage:** test
- **Imagen:** python:3.9
- **Acciones:**
  - Instala dependencias
  - Ejecuta pytest
  - Genera reporte JUnit XML
- **Artifacts:** test-reports/

#### Job 2: `build_app`
- **Stage:** build
- **Imagen:** python:3.9
- **Acciones:**
  - Verifica que la aplicación se puede construir
  - Prepara artefactos para siguientes stages
- **Artifacts:** src/, requirements.txt, tests/

#### Job 3: `dependency_check`
- **Stage:** security
- **Imagen:** docker:25.0.3
- **Servicios:** docker:25.0.3-dind
- **Acciones:**
  - Crea entorno virtual con dependencias
  - Ejecuta OWASP Dependency-Check
  - Escanea dependencias y código fuente
  - Genera reportes HTML, JSON, XML
- **Cache:** Base de datos NVD (`.dependency-check-data/`)
- **Artifacts:** reports/dependency-check/
- **Características especiales:**
  - Cache de base de datos NVD para optimización
  - Lógica para usar `--noupdate` si hay cache válido
  - Reintento automático si falla la actualización

#### Job 4: `zap_scan`
- **Stage:** security
- **Imagen:** docker:24-dind
- **Servicios:** docker:24-dind
- **Acciones:**
  - Construye imagen Docker de la aplicación
  - Inicia aplicación en contenedor
  - Ejecuta OWASP ZAP baseline scan
  - Genera reportes HTML y JSON
- **Artifacts:** reports/zap/
- **Características especiales:**
  - Docker-in-Docker para ejecutar aplicación
  - Espera a que aplicación esté lista (health check)
  - Escaneo completo de la aplicación web

**Captura necesaria:**
- Contenido completo de `.gitlab-ci.yml`
- Secciones individuales de cada job

---

### Paso 7: Configuración del Repositorio GitLab
**Descripción:** Se configuró el repositorio en GitLab y se realizaron commits iniciales.

**Acciones realizadas:**
1. Creación del repositorio en GitLab
2. Inicialización de Git local
3. Configuración de remote
4. Primer commit con código inicial
5. Push al repositorio remoto

**Comandos ejecutados:**
```bash
git init
git add .
git commit -m "Commit inicial"
git remote add origin <url-gitlab>
git push -u origin main
```

**Captura necesaria:**
- Repositorio en GitLab
- Historial de commits

---

## FASE 4: EJECUCIÓN Y ANÁLISIS

### Paso 8: Primera Ejecución del Pipeline
**Descripción:** Se ejecutó el pipeline por primera vez después del push inicial.

**Proceso:**
1. Push de código activa el pipeline automáticamente
2. Pipeline inicia ejecución de jobs en orden
3. Cada job se ejecuta en un runner de GitLab

**Captura necesaria:**
- Pipeline iniciado en GitLab
- Vista general del pipeline con todos los jobs

---

### Paso 9: Ejecución de Pruebas Unitarias
**Descripción:** El job `unit_tests` ejecuta las pruebas automatizadas.

**Proceso:**
1. Job inicia con imagen python:3.9
2. Instala dependencias desde requirements.txt
3. Ejecuta pytest con opciones de reporte
4. Genera reporte JUnit XML
5. Job marca como passed o failed

**Problemas encontrados y resueltos:**
- **Error inicial:** Test fallaba por comparación de bytes vs string
  - **Solución:** Cambiar `b'success'` a `'success'`
- **Error inicial:** Test fallaba por tabla no existente
  - **Solución:** Llamar `init_db()` en el fixture de pruebas

**Captura necesaria:**
- Logs del job `unit_tests`
- Job marcado como passed

---

### Paso 10: Análisis con OWASP Dependency-Check
**Descripción:** Se ejecuta el análisis de dependencias para detectar vulnerabilidades conocidas.

**Proceso detallado:**

1. **Preparación:**
   - Job inicia con Docker-in-Docker
   - Crea directorios para reportes y cache
   - Verifica conexión con Docker daemon

2. **Verificación de Cache:**
   - Revisa si existe base de datos NVD en cache
   - Verifica tamaño de `odc.mv.db` (> 1MB)
   - Decide si usar `--noupdate`

3. **Instalación de Dependencias:**
   - Crea entorno virtual temporal
   - Instala dependencias desde requirements.txt
   - Prepara entorno para escaneo

4. **Ejecución de Dependency-Check:**
   - Escanea entorno virtual (paquetes instalados)
   - Escanea código fuente
   - Consulta base de datos NVD
   - Genera reportes en múltiples formatos

5. **Optimizaciones implementadas:**
   - Cache de base de datos NVD (reduce tiempo de 10-30 min a < 1 min)
   - Uso condicional de `--noupdate`
   - Reintento automático si falla actualización

**Problemas encontrados y resueltos:**
- **Problema:** Base de datos NVD se descargaba en cada ejecución
  - **Solución:** Implementación de cache con GitLab CI cache
- **Problema:** Dependency-Check fallaba si NVD no se actualizaba
  - **Solución:** Lógica para verificar tamaño de DB y usar `--noupdate` condicionalmente
- **Problema:** No se generaban reportes
  - **Solución:** Corrección de permisos y rutas de volúmenes Docker

**Captura necesaria:**
- Logs de Dependency-Check iniciando
- Descarga de base de datos NVD
- Dependency-Check completado
- Reporte HTML de Dependency-Check

---

### Paso 11: Análisis con OWASP ZAP
**Descripción:** Se ejecuta el escaneo dinámico de seguridad de la aplicación web.

**Proceso detallado:**

1. **Construcción de Imagen:**
   - Crea Dockerfile temporal para la aplicación
   - Construye imagen Docker con Flask app
   - Tag: `flask-app:test`

2. **Inicio de Aplicación:**
   - Ejecuta aplicación en contenedor Docker
   - Expone puerto 5000
   - Espera a que aplicación esté lista (health check)

3. **Ejecución de ZAP:**
   - Ejecuta ZAP en contenedor separado
   - Conecta a aplicación mediante red Docker
   - Realiza spider (descubrimiento de URLs)
   - Realiza active scan (pruebas de seguridad)
   - Genera reportes HTML y JSON

4. **Finalización:**
   - Detiene y elimina contenedor de aplicación
   - Guarda reportes como artifacts

**Problemas encontrados y resueltos:**
- **Problema:** Imagen `owasp/zap2docker-stable` no disponible
  - **Solución:** Cambio a `ghcr.io/zaproxy/zaproxy:stable`
- **Problema:** Error de permisos al escribir reportes
  - **Solución:** `chmod -R 777` en directorio de reportes y usuario `zap:zap`
- **Problema:** Aplicación no estaba lista cuando ZAP iniciaba
  - **Solución:** Implementación de health check con retry loop

**Captura necesaria:**
- Logs de construcción de imagen
- Logs de aplicación iniciando
- Logs de ZAP escaneando
- ZAP completado
- Reporte HTML de ZAP

---

## FASE 5: ANÁLISIS DE RESULTADOS

### Paso 12: Revisión de Reportes de Dependency-Check
**Descripción:** Se revisaron los reportes generados por Dependency-Check.

**Contenido de los reportes:**
- Lista de dependencias analizadas
- Vulnerabilidades encontradas (CVEs)
- CVSS scores de vulnerabilidades
- Recomendaciones de actualización

**Vulnerabilidades típicas encontradas:**
- Dependencias desactualizadas
- CVEs conocidas en versiones específicas
- Recomendaciones de actualización

**Captura necesaria:**
- Resumen del reporte Dependency-Check
- Detalle de una vulnerabilidad CVE específica
- Lista de dependencias analizadas

---

### Paso 13: Revisión de Reportes de OWASP ZAP
**Descripción:** Se revisaron los reportes generados por ZAP.

**Vulnerabilidades típicas encontradas:**
- Headers de seguridad faltantes (X-Frame-Options, CSP, etc.)
- Exposición de información del servidor
- Configuraciones inseguras
- Posibles vulnerabilidades XSS (en versiones vulnerables)

**Captura necesaria:**
- Lista de vulnerabilidades en reporte ZAP
- Detalle de vulnerabilidad específica (ej: headers faltantes)
- Resumen de severidades

---

## FASE 6: REMEDIACIÓN

### Paso 14: Corrección de Vulnerabilidades
**Descripción:** Se aplicaron correcciones basadas en los hallazgos de seguridad.

**Correcciones aplicadas:**
1. **Código seguro implementado:**
   - Consultas parametrizadas para prevenir SQL Injection
   - Sanitización de entrada para prevenir XSS
   - Validación de entrada

2. **Mejoras de configuración:**
   - Archivo de supresiones para falsos positivos
   - Optimización de cache de NVD

**Captura necesaria:**
- Código antes de corrección
- Código después de corrección
- Commit de correcciones
- Pipeline ejecutado después de correcciones

---

## FASE 7: DOCUMENTACIÓN

### Paso 15: Creación de Documentación
**Descripción:** Se creó documentación del proyecto.

**Archivos de documentación:**
- `README.md` - Documentación principal
- `INFORME_SEGURIDAD.md` - Informe detallado de seguridad
- `dependency-check-suppressions.xml` - Supresiones de falsos positivos

**Captura necesaria:**
- Contenido del README
- Secciones del informe de seguridad

---

## RESUMEN DE PROBLEMAS Y SOLUCIONES

### Problemas Técnicos Resueltos:

1. **Tests fallando:**
   - Error: Comparación bytes vs string
   - Solución: Corregir assert en test

2. **Base de datos no inicializada:**
   - Error: Tabla users no existe
   - Solución: Llamar init_db() en fixture

3. **Dependency-Check lento:**
   - Problema: Descarga NVD en cada ejecución
   - Solución: Implementar cache de GitLab CI

4. **Dependency-Check no genera reportes:**
   - Problema: Permisos y rutas incorrectas
   - Solución: Corrección de permisos y volúmenes Docker

5. **ZAP no puede escribir reportes:**
   - Problema: Permisos insuficientes
   - Solución: chmod y usuario correcto

6. **ZAP no encuentra aplicación:**
   - Problema: Aplicación no lista cuando ZAP inicia
   - Solución: Health check con retry

---

## MÉTRICAS DEL PROYECTO

- **Tiempo total de desarrollo:** ~2-3 semanas
- **Commits realizados:** ~10-15 commits
- **Jobs en pipeline:** 4 jobs
- **Tiempo de ejecución pipeline:** ~15-20 minutos
- **Vulnerabilidades detectadas:** Variable según versión de dependencias
- **Reportes generados:** 2 tipos (Dependency-Check y ZAP)

---

## TECNOLOGÍAS Y HERRAMIENTAS UTILIZADAS

- **Lenguaje:** Python 3.9
- **Framework:** Flask 2.3.3
- **Testing:** pytest, pytest-flask
- **CI/CD:** GitLab CI/CD
- **Seguridad:** OWASP ZAP, OWASP Dependency-Check
- **Contenedores:** Docker, Docker-in-Docker
- **Control de versiones:** Git, GitLab

---

## CUMPLIMIENTO NORMATIVO

- **NIST SP 800-53:**
  - RA-5: Vulnerability Scanning ✅
  - SA-11: Developer Security Testing ✅
  - SI-2: Flaw Remediation ✅

- **CIS Controls:**
  - 2.3: Software Inventory ✅
  - 3.4: Input Validation ✅
  - 6.1: Secure Development ✅

