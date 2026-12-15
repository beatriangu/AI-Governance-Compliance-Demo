"""Castilian presentation text. Domain values remain language neutral."""

from streamlit_demo.demo_data import Module
from streamlit_demo.i18n import tr

LANGUAGE = "es"
NAV = {"home": "Inicio", "evaluate": "Evaluación", "method": "Metodología",
       "technical": "Arquitectura", "cases": "Casos de prueba"}
SCOPE = ("Demo con casos ficticios. Evaluación preliminar y orientación tecnológica. "
         "No constituye dictamen jurídico, certificación ni garantía de cumplimiento.")
SUBTITLE = "European AI Governance & Compliance Assistant"
TAGLINE = "De la norma a la evidencia"
AUTHOR = "Bea Lamiquiz · B Chill"
MODULE_COPY = {
    Module.CONSULTATION: "Delimita el supuesto y explora roles, alcance y criterios de riesgo.",
    Module.LITERACY: "Revisa perfiles, medidas de apoyo y evidencias de aprendizaje.",
    Module.CHATBOTS: "Examina avisos, permisos, supervisión y escalado humano.",
    Module.POLICIES: "Contrasta el diseño de una política con su aplicación documentada.",
    Module.TRANSPARENCY: "Explora divulgación, marcado técnico y comunicación comercial.",
}
LABELS = {
    "yes": "Sí", "no": "No", "unknown": "No consta", "pending": "Pendiente",
    "current": "Actual", "future": "Futura", "not_applicable": "No aplica",
    "declared": "Declarada", "inspected": "Inspeccionada", "executed": "Ejecutada",
    "inactive": "Inactiva", "failed": "Fallida", "preview": "Previsualizada",
    "simulated": "Caso ficticio · resultado precalculado", "personal": "Personal no profesional",
    "professional": "Profesional", "commercial": "Comercial", "mixed": "Mixto",
    "system": "Sistema de IA", "gpai_model": "Modelo de IA de uso general",
    "research_pre_market": "Investigación previa a la comercialización",
    "development": "Desarrollo", "deployment": "Despliegue",
    "website": "Sitio web", "portfolio": "Portfolio", "instagram": "Instagram",
    "other": "Otro", "image": "Imagen", "audio": "Audio", "video": "Vídeo", "text": "Texto",
    "verified_fragment": "Fragmento contrastado", "reported_partial": "Contraste parcial reportado",
    "historical": "Antecedente histórico", "legislation": "Norma", "consolidation": "Consolidación",
    "guidance": "Directriz", "official_portal": "Portal oficial", "proposal": "Propuesta",
    "voluntary_code": "Código voluntario", "working_reference": "Referencia de trabajo",
    "unverified": "No verificado",
}


def label(value: str) -> str:
    return tr(LABELS.get(value, value))

MODULE_ICONS = {
    Module.CONSULTATION: "M12 3v17m-4 0h8M4 7h16M6 7l-3 6h6L6 7zm12 0-3 6h6l-3-6z",
    Module.LITERACY: "M12 6v14m0-14c-3-2-6-2-9-1v13c3-1 6-1 9 2 3-3 6-3 9-2V5c-3-1-6-1-9 1z",
    Module.CHATBOTS: "M4 4h16v12h-9l-5 4v-4H4zM8 10h8",
    Module.POLICIES: "M6 3h8l4 4v14H6zM14 3v5h4m-9 6 2 2 4-4",
    Module.TRANSPARENCY: "M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12zm13 0a3 3 0 1 1-6 0 3 3 0 0 1 6 0z",
}
MODULE_TOPICS = {
    Module.CONSULTATION: "Ámbito, roles y clasificación del riesgo",
    Module.LITERACY: "Artículo 4 · Alfabetización en IA",
    Module.CHATBOTS: "Artículo 50.1 y 50.5 · Aviso de interacción y accesibilidad",
    Module.POLICIES: "Gobernanza y evidencias de implantación",
    Module.TRANSPARENCY: "Artículo 50 · Divulgación y marcado técnico",
}
FLOW_STAGES = {
    "input": ("Entrada estructurada", "El usuario consulta un supuesto ficticio.", "Caso ficticio", "Datos de solo lectura", "Datos ficticios de solo lectura. El informe corresponde a estos valores."),
    "validate": ("Validación de datos", "Se comprueba la estructura del informe publicado.", "Entrada e informe", "Informe coherente", "La validación de estructura no acredita la veracidad de lo declarado."),
    "retrieve": ("Contexto normativo", "Un análisis jurídico requeriría fuentes contrastadas.", "Supuesto", "Referencias de contexto", "El informe precalculado no incluye citas normativas verificadas."),
    "engine": ("Evaluación conceptual", "Un evaluador vincularía los requisitos y las evidencias.", "Supuesto y evidencias", "Hallazgos y acciones", "Resultados precalculados para casos ficticios. La demo no realiza evaluaciones jurídicas en tiempo real."),
    "verify": ("Validación del resultado", "Se comprueban estados y referencias entre obligaciones, fuentes, evidencias y hallazgos.", "Informe publicado", "Relaciones verificables", "Las comprobaciones de coherencia son técnicas."),
    "report": ("Informe y trazabilidad", "La vista y la descarga muestran el mismo informe precalculado.", "Informe publicado", "Informe legible y JSON", "La evaluación es preliminar y está circunscrita al supuesto."),
}
