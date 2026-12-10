from agentos import knowledge

knowledge.insert(
    name="English Grammar Guide",
    path="docs/ingles.pdf",
    skip_if_exists=True,
)

print("Conocimiento cargado")