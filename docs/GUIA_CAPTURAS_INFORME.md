# Guía para Documentar el Proyecto con Capturas de Pantalla

## Estructura del Informe

### 1. PORTADA Y RESUMEN EJECUTIVO
**Capturas necesarias:** Ninguna (solo texto)

**Contenido:**
- Título del proyecto
- Nombre del estudiante
- Fecha
- Resumen ejecutivo (2-3 párrafos)

---

## PARTE 1: CONFIGURACIÓN INICIAL DEL PROYECTO

### 2. Estructura del Proyecto
**📸 CAPTURA 1: Estructura de directorios**
- **Qué capturar:** Explorador de archivos mostrando la estructura del proyecto
- **Ubicación:** `src/`, `tests/`, `reports/`, `.gitlab-ci.yml`, `requirements.txt`
- **Descripción:** "Estructura inicial del proyecto Flask con directorios organizados"

**Pasos a documentar:**
1. Creación de estructura de directorios
2. Organización de archivos fuente, pruebas y reportes

---

### 3. Configuración del Entorno
**📸 CAPTURA 2: Archivo requirements.txt**
- **Qué capturar:** Contenido del archivo `requirements.txt`
- **Descripción:** "Dependencias del proyecto instaladas"

**📸 CAPTURA 3: Instalación de dependencias**
- **Qué capturar:** Terminal ejecutando `pip install -r requirements.txt`
- **Descripción:** "Instalación de dependencias Python"

**Pasos a documentar:**
1. Creación del archivo `requirements.txt`
2. Instalación de dependencias con pip
3. Verificación de instalación

---

## PARTE 2: DESARROLLO DE LA APLICACIÓN

### 4. Código de la Aplicación Flask
**📸 CAPTURA 4: Archivo app.py (vista completa)**
- **Qué capturar:** Código completo de `src/app.py` en el editor
- **Descripción:** "Código principal de la aplicación Flask"

**📸 CAPTURA 5: Funciones vulnerables vs seguras**
- **Qué capturar:** Comparación lado a lado de código vulnerable y seguro
- **Ejemplo:** Función `get_users()` vs `get_users_safe()`
- **Descripción:** "Implementación de versiones vulnerable y segura para demostración"

**Pasos a documentar:**
1. Desarrollo de endpoints básicos
2. Implementación de versiones vulnerables (para demostración)
3. Implementación de versiones seguras con protecciones

---

### 5. Plantillas HTML
**📸 CAPTURA 6: Plantilla index.html**
- **Qué capturar:** Código de `src/templates/index.html`
- **Descripción:** "Plantilla principal de la aplicación"

**📸 CAPTURA 7: Plantilla search.html**
- **Qué capturar:** Código de `src/templates/search.html`
- **Descripción:** "Plantilla de búsqueda para demostración de XSS"

---

### 6. Pruebas de la Aplicación
**📸 CAPTURA 8: Ejecución local de la aplicación**
- **Qué capturar:** Terminal ejecutando `python src/app.py`
- **Descripción:** "Inicio de la aplicación Flask en modo desarrollo"

**📸 CAPTURA 9: Aplicación funcionando en navegador**
- **Qué capturar:** Navegador mostrando `http://localhost:5000`
- **Descripción:** "Aplicación ejecutándose correctamente"

**📸 CAPTURA 10: Endpoint /health**
- **Qué capturar:** Navegador o Postman mostrando respuesta JSON de `/health`
- **Descripción:** "Verificación del endpoint de salud"

**Pasos a documentar:**
1. Ejecución de la aplicación localmente
2. Pruebas de endpoints en el navegador
3. Verificación de funcionalidad básica

---

## PARTE 3: CONFIGURACIÓN DE CI/CD

### 7. Archivo .gitlab-ci.yml
**📸 CAPTURA 11: Estructura del pipeline**
- **Qué capturar:** Primera parte de `.gitlab-ci.yml` mostrando stages
- **Descripción:** "Configuración de stages del pipeline CI/CD"

**📸 CAPTURA 12: Job de pruebas unitarias**
- **Qué capturar:** Sección `unit_tests` del `.gitlab-ci.yml`
- **Descripción:** "Configuración del job de pruebas unitarias"

**📸 CAPTURA 13: Job de Dependency-Check**
- **Qué capturar:** Sección `dependency_check` del `.gitlab-ci.yml`
- **Descripción:** "Configuración del análisis de dependencias con OWASP Dependency-Check"

**📸 CAPTURA 14: Job de OWASP ZAP**
- **Qué capturar:** Sección `zap_scan` del `.gitlab-ci.yml`
- **Descripción:** "Configuración del escaneo de seguridad con OWASP ZAP"

**Pasos a documentar:**
1. Creación del archivo `.gitlab-ci.yml`
2. Configuración de stages (test, build, security, deploy)
3. Configuración de cada job individual
4. Configuración de artifacts y cache

---

### 8. Repositorio GitLab
**📸 CAPTURA 15: Repositorio en GitLab**
- **Qué capturar:** Página principal del repositorio en GitLab
- **Descripción:** "Repositorio del proyecto en GitLab"

**📸 CAPTURA 16: Historial de commits**
- **Qué capturar:** Historial de commits en GitLab
- **Descripción:** "Historial de desarrollo del proyecto"

---

## PARTE 4: EJECUCIÓN DEL PIPELINE

### 9. Pipeline en Ejecución
**📸 CAPTURA 17: Pipeline iniciado**
- **Qué capturar:** Vista del pipeline en GitLab mostrando jobs en ejecución
- **Descripción:** "Pipeline CI/CD iniciado después de push"

**📸 CAPTURA 18: Job de pruebas unitarias ejecutándose**
- **Qué capturar:** Logs del job `unit_tests` en ejecución
- **Descripción:** "Ejecución de pruebas unitarias en el pipeline"

**📸 CAPTURA 19: Job de pruebas unitarias exitoso**
- **Qué capturar:** Job `unit_tests` marcado como passed (✓)
- **Descripción:** "Pruebas unitarias completadas exitosamente"

---

### 10. Análisis de Seguridad - Dependency-Check
**📸 CAPTURA 20: Dependency-Check iniciado**
- **Qué capturar:** Logs iniciales del job `dependency_check`
- **Descripción:** "Inicio del análisis de dependencias"

**📸 CAPTURA 21: Descarga de base de datos NVD**
- **Qué capturar:** Logs mostrando descarga de datos NVD
- **Descripción:** "Actualización de base de datos de vulnerabilidades NVD"

**📸 CAPTURA 22: Dependency-Check completado**
- **Qué capturar:** Job `dependency_check` marcado como passed
- **Descripción:** "Análisis de dependencias completado"

**📸 CAPTURA 23: Reporte de Dependency-Check (HTML)**
- **Qué capturar:** Vista previa del reporte HTML de Dependency-Check
- **Ubicación:** Descargar artifact y abrir en navegador
- **Descripción:** "Reporte HTML generado por Dependency-Check"

**Pasos a documentar:**
1. Push de código a GitLab
2. Activación automática del pipeline
3. Ejecución de Dependency-Check
4. Descarga y revisión de reportes

---

### 11. Análisis de Seguridad - OWASP ZAP
**📸 CAPTURA 24: ZAP iniciado**
- **Qué capturar:** Logs iniciales del job `zap_scan`
- **Descripción:** "Inicio del escaneo de seguridad con OWASP ZAP"

**📸 CAPTURA 25: Construcción de imagen Docker**
- **Qué capturar:** Logs mostrando construcción de imagen de la aplicación
- **Descripción:** "Construcción de imagen Docker para escaneo ZAP"

**📸 CAPTURA 26: Aplicación iniciada en contenedor**
- **Qué capturar:** Logs mostrando aplicación Flask iniciada
- **Descripción:** "Aplicación ejecutándose en contenedor para escaneo"

**📸 CAPTURA 27: Escaneo ZAP en progreso**
- **Qué capturar:** Logs de ZAP realizando spider y active scan
- **Descripción:** "ZAP realizando escaneo de vulnerabilidades"

**📸 CAPTURA 28: ZAP completado**
- **Qué capturar:** Job `zap_scan` marcado como passed
- **Descripción:** "Escaneo ZAP completado exitosamente"

**📸 CAPTURA 29: Reporte de ZAP (HTML)**
- **Qué capturar:** Vista previa del reporte HTML de ZAP
- **Ubicación:** Descargar artifact y abrir en navegador
- **Descripción:** "Reporte HTML generado por OWASP ZAP"

**Pasos a documentar:**
1. Configuración de Docker-in-Docker
2. Construcción de imagen de la aplicación
3. Ejecución de ZAP contra la aplicación
4. Revisión de vulnerabilidades encontradas

---

## PARTE 5: RESULTADOS Y ANÁLISIS

### 12. Reportes de Seguridad
**📸 CAPTURA 30: Resumen de vulnerabilidades Dependency-Check**
- **Qué capturar:** Sección de resumen del reporte Dependency-Check
- **Descripción:** "Resumen de vulnerabilidades encontradas en dependencias"

**📸 CAPTURA 31: Detalle de vulnerabilidad CVE**
- **Qué capturar:** Detalle de una vulnerabilidad específica en Dependency-Check
- **Descripción:** "Ejemplo de vulnerabilidad CVE detectada"

**📸 CAPTURA 32: Vulnerabilidades encontradas por ZAP**
- **Qué capturar:** Lista de vulnerabilidades en el reporte ZAP
- **Descripción:** "Vulnerabilidades detectadas por OWASP ZAP"

**📸 CAPTURA 33: Detalle de vulnerabilidad ZAP (ej: XSS)**
- **Qué capturar:** Detalle de una vulnerabilidad específica (ej: XSS)
- **Descripción:** "Detalle de vulnerabilidad XSS detectada"

**📸 CAPTURA 34: Detalle de vulnerabilidad ZAP (ej: Headers faltantes)**
- **Qué capturar:** Detalle de headers de seguridad faltantes
- **Descripción:** "Headers de seguridad HTTP faltantes detectados"

---

### 13. Artifacts en GitLab
**📸 CAPTURA 35: Artifacts disponibles**
- **Qué capturar:** Sección de artifacts en el pipeline de GitLab
- **Descripción:** "Artifacts generados por el pipeline (reportes de seguridad)"

**📸 CAPTURA 36: Descarga de artifacts**
- **Qué capturar:** Descarga de archivos de reportes
- **Descripción:** "Descarga de reportes de seguridad desde GitLab"

---

## PARTE 6: REMEDIACIÓN Y MEJORAS

### 14. Corrección de Vulnerabilidades
**📸 CAPTURA 37: Código antes de corrección (vulnerable)**
- **Qué capturar:** Código vulnerable en el editor
- **Descripción:** "Código vulnerable antes de aplicar correcciones"

**📸 CAPTURA 38: Código después de corrección (seguro)**
- **Qué capturar:** Código corregido en el editor
- **Descripción:** "Código seguro después de aplicar correcciones"

**📸 CAPTURA 39: Commit de corrección**
- **Qué capturar:** Mensaje de commit con correcciones
- **Descripción:** "Commit de correcciones de seguridad"

**📸 CAPTURA 40: Pipeline después de correcciones**
- **Qué capturar:** Pipeline ejecutado después de correcciones (menos vulnerabilidades)
- **Descripción:** "Resultados del pipeline después de aplicar correcciones"

---

## PARTE 7: DOCUMENTACIÓN Y CONCLUSIÓN

### 15. Documentación del Proyecto
**📸 CAPTURA 41: README.md**
- **Qué capturar:** Contenido del README.md
- **Descripción:** "Documentación del proyecto"

**📸 CAPTURA 42: Archivo de supresiones**
- **Qué capturar:** `dependency-check-suppressions.xml`
- **Descripción:** "Configuración de supresiones de falsos positivos"

---

## ORDEN RECOMENDADO DE CAPTURAS PARA EL INFORME

### Sección 1: Introducción (5-7 capturas)
1. Estructura del proyecto
2. requirements.txt
3. Instalación de dependencias
4. app.py completo
5. Aplicación funcionando en navegador

### Sección 2: Configuración CI/CD (8-10 capturas)
6. .gitlab-ci.yml - Estructura
7. .gitlab-ci.yml - Pruebas unitarias
8. .gitlab-ci.yml - Dependency-Check
9. .gitlab-ci.yml - OWASP ZAP
10. Repositorio en GitLab
11. Historial de commits

### Sección 3: Ejecución del Pipeline (10-12 capturas)
12. Pipeline iniciado
13. Pruebas unitarias ejecutándose
14. Pruebas unitarias exitosas
15. Dependency-Check iniciado
16. Descarga NVD
17. Dependency-Check completado
18. Reporte Dependency-Check
19. ZAP iniciado
20. Construcción Docker
21. ZAP escaneando
22. ZAP completado
23. Reporte ZAP

### Sección 4: Resultados (8-10 capturas)
24. Resumen Dependency-Check
25. Detalle CVE
26. Vulnerabilidades ZAP
27. Detalle XSS
28. Headers faltantes
29. Artifacts disponibles
30. Comparación antes/después

### Sección 5: Conclusiones (3-5 capturas)
31. README
32. Pipeline final exitoso
33. Métricas de seguridad

---

## CONSEJOS PARA LAS CAPTURAS

### Calidad de las Capturas
- ✅ Usar resolución alta (1920x1080 o superior)
- ✅ Recortar para mostrar solo lo relevante
- ✅ Agregar anotaciones cuando sea necesario
- ✅ Usar números o flechas para señalar elementos importantes
- ✅ Mantener consistencia en el tamaño de las capturas

### Herramientas Recomendadas
- **Windows:** Herramienta de recorte (Win + Shift + S)
- **Anotaciones:** Paint, Snagit, o herramientas online
- **Organización:** Crear carpetas por sección

### Formato de Nombres
```
01_estructura_proyecto.png
02_requirements_txt.png
03_instalacion_dependencias.png
04_app_py_completo.png
...
```

---

## CHECKLIST DE CAPTURAS

- [ ] Estructura del proyecto
- [ ] requirements.txt
- [ ] Instalación de dependencias
- [ ] app.py completo
- [ ] Código vulnerable vs seguro
- [ ] Plantillas HTML
- [ ] Aplicación funcionando
- [ ] .gitlab-ci.yml completo
- [ ] Repositorio GitLab
- [ ] Pipeline iniciado
- [ ] Pruebas unitarias
- [ ] Dependency-Check ejecutándose
- [ ] Dependency-Check completado
- [ ] Reporte Dependency-Check
- [ ] ZAP ejecutándose
- [ ] ZAP completado
- [ ] Reporte ZAP
- [ ] Vulnerabilidades encontradas
- [ ] Artifacts
- [ ] Correcciones aplicadas
- [ ] Pipeline final

---

## ESTRUCTURA SUGERIDA DEL INFORME

1. **Portada**
2. **Resumen Ejecutivo**
3. **Introducción**
   - Objetivos del proyecto
   - Tecnologías utilizadas
4. **Desarrollo de la Aplicación**
   - Estructura del proyecto
   - Código de la aplicación
   - Funcionalidades implementadas
5. **Configuración del Pipeline CI/CD**
   - Configuración de GitLab CI/CD
   - Jobs configurados
6. **Análisis de Seguridad**
   - OWASP Dependency-Check
   - OWASP ZAP
   - Resultados obtenidos
7. **Remediación de Vulnerabilidades**
   - Vulnerabilidades encontradas
   - Correcciones aplicadas
   - Resultados después de correcciones
8. **Conclusiones**
   - Logros alcanzados
   - Aprendizajes
   - Mejoras futuras
9. **Referencias**

---

**Total estimado de capturas: 35-45 capturas**

**Tiempo estimado para tomar todas las capturas: 2-3 horas**

