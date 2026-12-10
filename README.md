# Práctica de Agno n.º 1: Agente Profesor de Idiomas

**Facultad:** Ciencias de la Vida y Tecnología
**Carrera:** Software
**Asignatura:** Perspectiva de la Inteligencia Artificial
**Docente:** Ing. Israel Gómez Calderón, Mg.
**Estudiante:** Jaime Joustin Quijije Suárez

Agente de IA especializado en la enseñanza de idiomas, desarrollado con el framework **Agno**. Integra una interfaz de usuario de código abierto (Agent UI), una base de conocimiento vectorial (PostgreSQL + PgVector) y herramientas que amplían sus capacidades.

## Objetivos

- Integrar **Agent UI**, la interfaz de usuario de código abierto de Agno, para conversar con el agente y visualizar la interacción.
- Conectar **PostgreSQL con PgVector** para almacenar representaciones vectoriales y recuperar información de un documento de referencia.
- Personalizar el agente mediante una descripción y un conjunto de instrucciones que definen su función como profesor de idiomas.
- Incorporar herramientas al agente: búsqueda en la web y una función personalizada para extraer texto de páginas web.

## Arquitectura

| Componente | Tecnología | Función |
|---|---|---|
| Interfaz | Agent UI (Next.js) en `localhost:3000` | Chat, sesiones y visualización de herramientas |
| Backend | Agno AgentOS (FastAPI) en `localhost:7777` | Expone el agente y la API (`/docs`, sessions) |
| Modelo | Google Gemini (`gemini-3.5-flash-lite`) | Razonamiento y respuestas del agente |
| Base vectorial | PostgreSQL + PgVector (Docker, puerto 5532) | Embeddings del PDF en PgVector; PostgreSQL almacena las sesiones por separado |
| Herramientas | `WebSearchTools` + `leer_pagina_web` | Búsqueda y lectura de páginas web |

## Estructura del proyecto

```
agente-idiomas/
├── agentos.py                 # Agente, knowledge, herramientas y AgentOS
├── cargar_conocimiento.py     # Carga el PDF a la base vectorial
├── docs/
│   └── ingles.pdf             # English Grammar Guide
├── agent-ui/                  # Interfaz web (Agent UI)
├── .env                       # Variables de entorno (NO se sube a GitHub)
└── README.md
```

## El agente

**Profesor de Idiomas** (`id: profesor-idiomas`) es un profesor profesional y paciente que enseña múltiples idiomas. Sus instrucciones:

- Pregunta al estudiante qué idioma quiere aprender y su nivel (A1-C2).
- Explica en el idioma del estudiante y practica en el idioma objetivo.
- Corrige errores con amabilidad, mostrando la forma correcta y la regla.
- Busca primero en la base de conocimiento; si no hay información, usa la web.
- Termina cada explicación con un mini-ejercicio.

Guarda sesiones e historial en PostgreSQL y usa las últimas 5 interacciones como contexto.

## Herramientas del agente

| Herramienta | Tipo | Función |
|---|---|---|
| `WebSearchTools` | Incluida en Agno | Búsqueda en la web |
| `leer_pagina_web` | Personalizada (`@tool`) | Realiza una solicitud HTTP, extrae el texto visible del HTML con BeautifulSoup y devuelve los primeros 6000 caracteres |

## Requisitos previos

- Windows, PowerShell y Visual Studio Code
- Python 3
- Docker Desktop instalado y en ejecución
- Node.js (con npm y npx)
- Una clave de API de Gemini, generada desde [Google AI Studio](https://aistudio.google.com/apikey)

## Instalación

### 1. Crear la carpeta del proyecto y el entorno virtual

```powershell
mkdir agente-idiomas
cd agente-idiomas
python -m venv .venv
.venv\Scripts\activate
```

### 2. Instalar las dependencias de Python

```powershell
pip install -U agno "agno[os]" google-genai fastapi uvicorn sqlalchemy "psycopg[binary]" pgvector ddgs beautifulsoup4 requests pypdf python-dotenv
```

### 3. Configurar la clave de Gemini

La clave se proporciona con la variable de entorno `GOOGLE_API_KEY`. Puede definirse en PowerShell o en un archivo `.env`.

```powershell
# Opción A: en la terminal (PowerShell)
$env:GOOGLE_API_KEY="TU_CLAVE_DE_GEMINI"
```

```env
# Opción B: archivo .env
GOOGLE_API_KEY=TU_CLAVE_DE_GEMINI
```



### 4. Levantar la base de datos vectorial con Docker

```powershell
docker run -d --name pgvector -e POSTGRES_DB=ai -e POSTGRES_USER=ai -e POSTGRES_PASSWORD=ai -p 5532:5432 pgvector/pgvector:pg16
```

El puerto 5532 del equipo se conecta con el puerto 5432 del contenedor.

### 5. Iniciar el backend (AgentOS)

```powershell
python agentos.py
```

El servidor queda en `http://localhost:7777`. La documentación interactiva de la API está en `http://localhost:7777/docs`.

### 6. Cargar el documento en la base vectorial

Coloca el PDF en `docs/ingles.pdf` y ejecuta:

```powershell
python cargar_conocimiento.py
```

El mensaje `Upserted batch of 4 documents` indica que se insertaron o actualizaron cuatro fragmentos del documento.

### 7. Instalar e iniciar Agent UI

```powershell
npx create-agent-ui@latest
cd agent-ui
npm run dev
```

Abre `http://localhost:3000`, configura el endpoint `http://localhost:7777` en la barra lateral y, cuando aparezca el indicador de conexión, selecciona el agente **Profesor de Idiomas**.

## Seguridad

AgentOS permite configurar una clave de acceso mediante `OS_SECURITY_KEY`. Si se habilita, la interfaz debe enviar el token correspondiente. En las pruebas locales se trabajó sin autenticación; por ello, el servicio debe mantenerse en el entorno de desarrollo y no exponerse públicamente sin protección.

## Pruebas realizadas

| Prueba | Qué se verifica | Resultado |
|---|---|---|
| 1. Presentación y búsqueda web | Personalidad del agente y herramienta de búsqueda | Se presenta como profesor, pregunta idioma y nivel; usa BÚSQUEDA WEB |
| 2. Base vectorial | Consulta del PDF English Grammar Guide | Usa BASE_DE_CONOCIMIENTO_DE_BÚSQUEDA y responde con los errores del PDF |
| 3. Herramienta personalizada | `leer_pagina_web` con una URL | Se ejecutan LEER_PAGINA_WEB y BÚSQUEDA WEB; genera ejercicios |
| 4. Sesiones y memoria | Historial por sesión | Recuerda el nombre y el nivel A2; sesiones listadas en la barra lateral |

### Limitaciones observadas

- La lectura directa de `https://en.wikipedia.org/wiki/English_grammar` no se completó: el agente indicó que no pudo acceder al contenido y generó ejercicios sobre conceptos generales. La prueba demuestra la invocación de las herramientas, pero no que los ejercicios provengan de esa página.
- La recuperación de los siete temas del PDF coincide con el documento, pero algunas explicaciones, traducciones o correcciones generadas por el modelo presentaron imprecisiones. Las respuestas deben revisarse.

## Trabajo futuro

- Incorporar autenticación por usuario.
- Ampliar la base de conocimiento con materiales de otros idiomas.
- Mejorar el manejo de páginas que limitan las solicitudes automáticas.
- Evaluar otros modelos para aumentar la precisión de las respuestas.

## Referencias

- Agno. (s. f.). Agent UI: interfaz de código abierto para AgentOS. https://docs.agno.com/other/agent-ui
- Agno. (s. f.). Manage Knowledge. https://docs.agno.com/agent-os/knowledge/manage-knowledge
- Agno. (s. f.). What is AgentOS? https://docs.agno.com/agent-os/introduction
