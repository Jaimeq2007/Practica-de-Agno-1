from agno.agent import Agent
from agno.models.google import Gemini
from agno.db.postgres import PostgresDb
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.google import GeminiEmbedder
from agno.vectordb.pgvector import PgVector, SearchType
from agno.tools import tool
from agno.tools.websearch import WebSearchTools
from agno.os import AgentOS
import requests
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv

load_dotenv(override=True)

from agno.agent import Agent
db_url = "postgresql+psycopg://ai:ai@localhost:5532/ai"

# 1) Base de datos (sesiones, historial, contenido del knowledge)
db = PostgresDb(db_url=db_url)

# 2) Base de conocimiento con vector DB
knowledge = Knowledge(
    name="Material de idiomas",
    vector_db=PgVector(
        table_name="idiomas_knowledge",
        db_url=db_url,
        search_type=SearchType.hybrid,
        embedder=GeminiEmbedder(),
    ),
    contents_db=db,
)

# 3) Herramienta personalizada (scraping de una página)
@tool
def leer_pagina_web(url: str) -> str:
    """Descarga una página web y devuelve su texto, útil para extraer
    ejemplos de gramática o vocabulario de un recurso online."""
    html = requests.get(url, timeout=15).text
    texto = BeautifulSoup(html, "html.parser").get_text(separator=" ", strip=True)
    return texto[:6000]

# 4) El agente personalizado
profesor = Agent(
    id="profesor-idiomas",
    name="Profesor de Idiomas",
    model=Gemini(id="gemini-3.5-flash-lite"),
    description="Profesor profesional y paciente que enseña múltiples idiomas.",
    instructions=[
        "Pregunta al estudiante qué idioma quiere aprender y su nivel (A1-C2).",
        "Explica en el idioma del estudiante y practica en el idioma objetivo.",
        "Corrige errores con amabilidad, mostrando la forma correcta y la regla.",
        "Busca primero en la base de conocimiento; si no hay información, usa la web.",
        "Termina cada explicación con un mini-ejercicio.",
    ],
    knowledge=knowledge,
    search_knowledge=True,
    tools=[WebSearchTools(), leer_pagina_web],
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
    markdown=True,
)

agent_os = AgentOS(agents=[profesor], knowledge=[knowledge])
app = agent_os.get_app()

if __name__ == "__main__":
    # Cargar material al vector DB (ejecutar una vez; luego puedes comentarlo)
    # knowledge.insert
    agent_os.serve(app="agentos:app", reload=True)