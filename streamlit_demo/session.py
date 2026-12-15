"""Immutable per-session navigation and selection of approved fictional inputs."""

from dataclasses import dataclass, replace
from typing import Literal

from streamlit_demo.demo_data import CaseInput, Evaluation, Module, load_reports

Step = Literal["module", "case", "configure", "review", "result"]


def load_catalog_cases() -> tuple[CaseInput, ...]:
    return tuple(record.input for record in load_reports().values())


@dataclass(frozen=True)
class Workspace:
    page: str = "home"
    step: Step = "module"
    module: Module | None = None
    draft: CaseInput | None = None
    result: Evaluation | None = None
    revision: int = 0

    def choose_module(self, module: Module) -> "Workspace":
        return replace(self, page="evaluate", step="case", module=module, draft=None,
                       result=None, revision=self.revision + 1)

    def choose_case(self, case: CaseInput) -> "Workspace":
        if case.details.module != self.module:
            raise ValueError("El caso no pertenece al módulo seleccionado.")
        if self.draft is not None and self.draft.case_id == case.case_id:
            return replace(self, step="configure")
        return replace(self, step="configure", draft=case, result=None, revision=self.revision + 1)

    def reset(self) -> "Workspace":
        return Workspace(page="evaluate", revision=self.revision + 1)


@dataclass(frozen=True)
class Field:
    key: str
    caption: str
    options: tuple[str, ...] = ("unknown", "yes", "no")
    help: str | None = None


FIELDS = {
    Module.CONSULTATION: (
        Field("subject_kind", "Objeto de la consulta", ("unknown", "system", "gpai_model")),
        Field("phase", "Fase del supuesto", ("unknown", "research_pre_market", "development", "deployment")),
        Field("real_world_testing", "¿Hay pruebas en condiciones reales?"),
        Field("third_party_api", "¿Se integra una API de terceros?"),
        Field("supplies_under_own_name", "¿Se ofrece bajo nombre propio?"),
        Field("uses_under_authority", "¿Se usa bajo la autoridad del operador?"),
        Field("annex_iii_use", "¿Consta una finalidad del anexo III?", help="Selecciona «No consta» si el supuesto no identifica el uso."),
    ),
    Module.LITERACY: (
        Field("delivery", "¿Consta que se impartió el taller?"),
        Field("attendance", "¿Hay evidencia de asistencia?"),
        Field("learning_evidence", "¿Hay evidencia de aprendizaje?", help="La asistencia y el aprendizaje se registran por separado."),
    ),
    Module.CHATBOTS: (
        Field("direct_interaction", "¿Hay interacción directa con personas?"),
        Field("human_oversight", "¿Se declara supervisión humana?"),
        Field("human_approval", "¿Las acciones requieren aprobación humana?"),
        Field("activity_records", "¿Hay registros de actividad?"),
        Field("escalates_to_human", "¿Existe derivación a una persona?"),
    ),
    Module.POLICIES: (
        Field("approved", "¿La política está aprobada?"),
        Field("implemented", "¿Consta su implantación?", help="La aprobación documental y la aplicación efectiva son evidencias distintas."),
        Field("incident_reported", "¿Se ha declarado un incidente ficticio?"),
    ),
    Module.TRANSPARENCY: (
        Field("channel", "Canal ficticio", ("instagram", "website", "portfolio", "other")),
        Field("purpose_type", "Finalidad", ("unknown", "personal", "professional", "commercial", "mixed")),
        Field("content_medium", "Formato de la pieza", ("unknown", "image", "audio", "video", "text")),
        Field("synthetic_origin", "¿Se declara un origen sintético?", help="La apariencia visual no acredita el origen."),
        Field("visible_disclosure", "¿Consta un aviso visible?"),
        Field("technical_marking", "¿Consta marcado técnico?"),
        Field("potential_deepfake", "¿Se indica una posible ultrafalsificación?"),
        Field("public_interest_text", "¿Es un texto de interés público?"),
        Field("human_editorial_review", "¿Consta revisión humana o control editorial?"),
        Field("editorial_responsibility", "¿Consta responsabilidad editorial?"),
    ),
}
