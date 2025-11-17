# Interfaz Web de Deriva

Guía completa para usar la interfaz web de Deriva - controla todo desde tu navegador.

---

## 🚀 Inicio Rápido

### 1. Instalar Dependencias

Si aún no has instalado las dependencias:

```bash
pip install -r requirements.txt
```

### 2. Inicializar Deriva

```bash
python -m deriva init
```

### 3. Iniciar la Interfaz Web

```bash
python -m deriva web
```

O especificar puerto:

```bash
python -m deriva web --host 0.0.0.0 --port 8080
```

### 4. Abrir en el Navegador

Abre tu navegador en:
```
http://127.0.0.1:8000
```

---

## 📱 Características de la Interfaz

### Dashboard Principal

**Ruta:** `/`

**Características:**
- ✅ Estado actual del sistema (Running/Idle)
- 📊 Estadísticas de los últimos 7 días
- 🎯 Gestión de seed concepts (agregar/eliminar)
- 🔄 Conceptos driftados recientemente
- 📝 Log de sesión en tiempo real
- ▶️ Botón para iniciar drift manualmente

**Acciones Rápidas:**
- **Start Drift**: Inicia una sesión de drift inmediata
- **Add Seed**: Agrega un nuevo concepto semilla
- **Remove Seed**: Elimina un seed (click en ×)

**Actualizaciones en Tiempo Real:**
- Estado de la sesión actual
- Logs de actividad
- Conceptos generados
- Errores y advertencias

---

### Configuración

**Ruta:** `/config`

**Parámetros de Deriva Semántica:**

1. **Chaos Level** (0.0 - 1.0)
   - Control deslizante visual
   - 0.0 = Conservador (cerca de tus intereses)
   - 1.0 = Caótico (máxima aleatoriedad)
   - Recomendado: 0.5

2. **Drift Distance** (min-max hops)
   - Distancia en saltos del grafo de conocimiento
   - Recomendado: 2-3 saltos
   - Menor = más cercano a seeds
   - Mayor = más aleatorio

3. **Concepts per Session**
   - Cuántos conceptos tangenciales generar
   - Recomendado: 5-8
   - Más conceptos = más queries = más tiempo

**Configuración de YouTube:**
- ✅ Enable/Disable YouTube injection
- Videos per query (1-5)
- Watch time range (min-max segundos)

**Configuración de Horario:**
- Frecuencia: Manual, 1h, 6h, 24h, 7d
- Horas preferidas: Selector visual 00:00-23:00
- Ideal: Solo noches (22:00-06:00)

**Configuración Avanzada:**
- Headless mode (no recomendado)
- Debug mode

**Guardar:** Click en "Save Configuration"

---

### Activity Logs

**Ruta:** `/logs`

**Vista de Estadísticas:**
- Total de actividades
- Actividades exitosas
- Conceptos únicos explorados
- Plataformas usadas
- Días activos

**Tabs:** 7 days / 30 days / 90 days

**Tabla de Actividades:**
| Columna | Descripción |
|---------|-------------|
| Time | Timestamp de la acción |
| Platform | YouTube, Reddit, Google, etc. |
| Concept | Concepto explorado |
| Query | Query de búsqueda |
| Action | search, watch, click, etc. |
| Status | ✅ Success / ❌ Error |

**Filtros:**
- Por plataforma (YouTube, Reddit, Google)
- Búsqueda por texto

**Acciones:**
- **Export CSV**: Descarga logs en formato CSV
- **Refresh**: Recarga logs
- **Load More**: Carga más registros

---

### Drift Graph Visualization

**Ruta:** `/visualization`

**Características:**

**Grafo Interactivo (D3.js):**
- 🔵 Nodos = Conceptos
- 🔗 Enlaces = Conexiones semánticas
- 🎨 Colores por distancia:
  - Azul: Seeds (distancia 0)
  - Amarillo: Drift nivel 1
  - Verde: Drift nivel 2
  - Rojo: Drift nivel 3
- 📏 Tamaño = Interestingness score

**Interacciones:**
- **Hover**: Muestra información del nodo
  - Título del concepto
  - Distancia desde seed
  - Score de interestingness
  - Número de conexiones
- **Drag**: Arrastra nodos para reorganizar
- **Zoom**: Scroll o botones de zoom
- **Pan**: Click y arrastra el fondo

**Controles:**
- 🔍+ Zoom In
- 🔍- Zoom Out
- 🔄 Reset View
- 📥 Download SVG

**Estadísticas del Grafo:**
- Total de nodos
- Total de enlaces
- Distancia máxima
- Grado promedio

---

## 🔄 Actualizaciones en Tiempo Real (WebSocket)

La interfaz usa WebSocket para actualizaciones en tiempo real:

**Eventos:**
- `session_started`: Sesión de drift iniciada
- `session_update`: Actualización de progreso
  - Seeds usados
  - Conceptos generados
  - Queries ejecutadas
  - Videos vistos
- `session_completed`: Sesión completada exitosamente
- `session_error`: Error durante la sesión
- `seed_added`: Seed agregado
- `seed_removed`: Seed eliminado
- `config_updated`: Configuración actualizada

**Notificaciones Toast:**
- 🟢 Success (verde)
- 🔴 Error (rojo)
- 🟡 Warning (amarillo)
- 🔵 Info (azul)

---

## ⌨️ Atajos de Teclado

- `Cmd/Ctrl + K`: Focus en búsqueda
- `Cmd/Ctrl + S`: Guardar configuración
- `Escape`: Limpiar búsqueda / cerrar

---

## 🎨 Tema Visual

**Dark Theme con Acentos Azules:**
- Fondo: Dark slate (#0f172a, #1e293b)
- Acento primario: Blue (#60a5fa)
- Acento secundario: Purple (#8b5cf6)
- Success: Green (#34d399)
- Error: Red (#f87171)

**Tipografía:**
- Sans-serif system font stack
- Monospace para logs

---

## 📊 Flujo de Uso Típico

### Primer Uso:

1. **Abrir web interface**: `python -m deriva web`
2. **Ir a Dashboard** → agregar seeds
3. **Ir a Config** → ajustar chaos level
4. **Volver a Dashboard** → click "Start Drift"
5. **Observar logs en tiempo real**
6. **Ir a Visualization** → ver grafo generado
7. **Ir a Logs** → ver estadísticas

### Uso Regular:

1. **Dashboard** → verificar estado
2. Click "Start Drift" cuando quieras
3. Ver progreso en tiempo real
4. Revisar logs periódicamente
5. Ajustar configuración según resultados

### Análisis:

1. **Logs** → ver qué conceptos se exploraron
2. **Visualization** → entender conexiones
3. **Export CSV** → análisis externo
4. **Ajustar** seeds o chaos level según necesidad

---

## 🔧 Configuración Avanzada

### Puerto y Host

```bash
# Localhost solo (default)
python -m deriva web

# Acceso desde red local
python -m deriva web --host 0.0.0.0 --port 8080

# Con auto-reload (desarrollo)
python -m deriva web --reload
```

### Variables de Entorno

Crear archivo `.env`:

```env
DERIVA_WEB_HOST=0.0.0.0
DERIVA_WEB_PORT=8080
DERIVA_DEBUG=false
```

### Reverse Proxy (Producción)

**Nginx:**

```nginx
server {
    listen 80;
    server_name deriva.example.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Seguridad

**⚠️ Importante:**
- No exponer directamente a Internet sin autenticación
- Usar solo en red local o VPN
- Considera agregar autenticación básica si necesitas acceso remoto

**Autenticación Básica (TODO en futuras versiones):**
- Login con usuario/contraseña
- API tokens
- OAuth2

---

## 🐛 Troubleshooting

### Error: "Address already in use"

**Problema:** Puerto 8000 ya está en uso

**Solución:**
```bash
# Usar otro puerto
python -m deriva web --port 8080

# O matar proceso en puerto 8000 (Linux/Mac)
lsof -ti:8000 | xargs kill -9
```

### No se conecta el WebSocket

**Problema:** Actualizaciones en tiempo real no funcionan

**Solución:**
- Verificar que no haya firewall bloqueando
- Verificar en consola del navegador (F12)
- Reiniciar el servidor web

### Grafo de visualización no carga

**Problema:** Página de visualization vacía

**Solución:**
- Verificar que D3.js cargó (revisar F12 → Network)
- Ejecutar al menos una sesión de drift primero
- Limpiar caché del navegador

### Logs no aparecen

**Problema:** Tabla de logs vacía

**Solución:**
- Verificar que database existe: `ls data/deriva.db`
- Ejecutar `deriva init` si no existe
- Ejecutar al menos una sesión de drift

---

## 📱 Responsive Design

La interfaz es responsive y funciona en:
- ✅ Desktop (óptimo)
- ✅ Tablet (funcional)
- ⚠️ Mobile (limitado)

**Recomendado:** Usar en desktop para mejor experiencia.

---

## 🔌 API REST

La interfaz web también expone una API REST:

### Endpoints Principales:

**Status:**
```http
GET /api/status
```

**Drift Sessions:**
```http
POST /api/drift/start
POST /api/drift/stop
```

**Seeds:**
```http
GET /api/seeds
POST /api/seeds
DELETE /api/seeds/{seed}
```

**Configuration:**
```http
GET /api/config
POST /api/config
```

**Logs:**
```http
GET /api/logs/recent?limit=50
GET /api/logs/stats?days=7
```

**WebSocket:**
```
ws://127.0.0.1:8000/ws
```

Ver documentación completa de API en: `http://127.0.0.1:8000/docs` (FastAPI auto-docs)

---

## 🎯 Casos de Uso

### Caso 1: Monitoreo Visual

**Objetivo:** Ver en tiempo real qué está haciendo Deriva

**Flujo:**
1. Abrir Dashboard
2. Start Drift
3. Observar session log en tiempo real
4. Ver estadísticas actualizarse

**Uso:** Debugging, aprendizaje, demos

### Caso 2: Experimentación

**Objetivo:** Probar diferentes configuraciones

**Flujo:**
1. Config → Chaos level = 0.3 → Save
2. Dashboard → Start Drift → observar
3. Config → Chaos level = 0.7 → Save
4. Dashboard → Start Drift → comparar
5. Logs → ver diferencias

**Uso:** Optimización, investigación

### Caso 3: Análisis Retrospectivo

**Objetivo:** Analizar actividad pasada

**Flujo:**
1. Logs → ver tabla completa
2. Filtrar por plataforma
3. Buscar conceptos específicos
4. Export CSV → análisis externo
5. Visualization → ver conexiones

**Uso:** Reportes, visualización de datos

### Caso 4: Gestión de Seeds

**Objetivo:** Mantener seeds actualizados

**Flujo:**
1. Dashboard → ver seeds actuales
2. Remove seeds obsoletos
3. Add new seeds según intereses
4. Config → ajustar chaos si necesario
5. Dashboard → test con Start Drift

**Uso:** Mantenimiento regular

---

## 🔮 Próximas Características

**En desarrollo (Roadmap):**
- [ ] Autenticación y multi-usuario
- [ ] Histórico de grafos (ver evolución)
- [ ] Comparación de sesiones
- [ ] Notificaciones push
- [ ] Temas personalizables
- [ ] Export de grafos como imagen
- [ ] Scheduler visual (calendar)
- [ ] Dashboard con métricas avanzadas
- [ ] Integración con plataformas adicionales

---

## 💡 Tips y Mejores Prácticas

1. **Mantener Web Interface Abierta:**
   - Ejecutar en segundo plano
   - Acceder cuando necesites

2. **Revisar Logs Regularmente:**
   - Verificar que no haya errores
   - Ajustar configuración si es necesario

3. **Experimentar con Chaos Level:**
   - Empezar conservador (0.3-0.5)
   - Incrementar gradualmente
   - Observar resultados

4. **Usar Visualization para Entender:**
   - Ver cómo se conectan conceptos
   - Identificar patrones
   - Encontrar seeds óptimos

5. **Export de Datos:**
   - Guardar CSV periódicamente
   - Crear visualizaciones externas
   - Análisis con Python/R

---

## 🤝 Contribuir

¿Ideas para mejorar la interfaz web?

- Reporta bugs en GitHub Issues
- Sugiere features en Discussions
- Envía Pull Requests
- Mejora documentación

---

**¡Disfruta la interfaz web de Deriva! 🌊**

**Para soporte:**
- Documentación: README.md, USAGE.md
- Issues: https://github.com/yourusername/deriva/issues
- Discussions: https://github.com/yourusername/deriva/discussions
