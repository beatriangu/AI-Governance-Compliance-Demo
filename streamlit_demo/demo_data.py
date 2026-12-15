"""Public presentation records. Loading a record performs no assessment."""

from datetime import date
from enum import StrEnum
from functools import cache
from pathlib import Path
from types import SimpleNamespace
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator


class Module(StrEnum):
    CONSULTATION = "consultation"
    LITERACY = "literacy"
    CHATBOTS = "chatbots"
    POLICIES = "policies"
    TRANSPARENCY = "transparency"


MODULE_LABELS = {
    Module.CONSULTATION: "Consulta AI Act",
    Module.LITERACY: "Formación y alfabetización",
    Module.CHATBOTS: "Chatbots y agentes",
    Module.POLICIES: "Políticas internas",
    Module.TRANSPARENCY: "Transparencia de IA",
}


class LegalStatus(StrEnum):
    DEMONSTRATED = "demonstrated"
    UNVERIFIED = "unverified"
    POSSIBLE_GAP = "possible_gap"
    NOT_APPLICABLE = "not_applicable"

    @property
    def label_es(self) -> str:
        return ("Cumplimiento demostrado", "No verificado", "Posible brecha", "No aplica")[list(LegalStatus).index(self)]


class Presentation(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, serialize_by_alias=True)


def _display_attributes(values):
    return SimpleNamespace(**{
        key: [SimpleNamespace(**entry) if isinstance(entry, dict) else entry for entry in value]
        if isinstance(value, list) else value
        for key, value in values.items()
    })


class Fact(Presentation):
    id: str
    statement: str
    kind: str


class Artifact(Presentation):
    id: str
    title: str
    excerpt: str
    locator: str
    fictional: Literal[True]


class CaseInput(Presentation):
    case_id: str
    title: str
    fictional: Literal[True]
    evaluation_date: date
    values: dict[str, JsonValue] = Field(alias="details")
    facts: tuple[Fact, ...]
    artifacts: tuple[Artifact, ...]

    @property
    def details(self):
        return _display_attributes(self.values)

    @model_validator(mode="after")
    def known_module(self) -> Self:
        Module(self.values.get("module"))
        return self


class Obligation(Presentation):
    id: str
    title: str
    subject: str
    applicability: Literal["yes", "no", "pending"]
    enforceability: str
    legal_status: LegalStatus
    rationale: str
    evidence_ids: tuple[str, ...]


class Evidence(Presentation):
    id: str
    status: str
    description: str
    input_ref: str | None
    locator: str | None


class Finding(Presentation):
    id: str
    summary: str
    evidence_ids: tuple[str, ...]
    obligation_ids: tuple[str, ...]


class Control(Presentation):
    id: str
    title: str
    status: str
    evidence_ids: tuple[str, ...]


class Action(Presentation):
    id: str
    action: str
    suggested_owner: str
    closure_evidence: str
    acceptance_criterion: str
    finding_ids: tuple[str, ...]


class Classification(Presentation):
    legal_risk: str | None
    operational_risk: str | None
    rationale: str


class Report(Presentation):
    case_id: str
    title: str
    modules: tuple[Module, ...]
    evaluation_date: date
    scope: str
    executive_summary: str
    roles: tuple[str, ...]
    classification: Classification | None
    limitations: tuple[str, ...]
    obligations: tuple[Obligation, ...]
    evidence: tuple[Evidence, ...]
    findings: tuple[Finding, ...]
    detailed_findings: tuple[Finding, ...]
    controls: tuple[Control, ...]
    actions: tuple[Action, ...]


class Evaluation(Presentation):
    schema_version: Literal["demo-1"]
    precomputed: Literal[True]
    input: CaseInput
    result: Report

    @model_validator(mode="after")
    def check_references(self) -> Self:
        report = self.result
        case = self.input
        if (case.case_id, case.evaluation_date, (case.details.module,)) != (
            report.case_id, report.evaluation_date, report.modules
        ):
            raise ValueError("The report must match its fictional input")
        findings = (*report.findings, *report.detailed_findings)
        evidence_ids = {row.id for row in report.evidence}
        obligation_ids = {row.id for row in report.obligations}
        finding_ids = {row.id for row in findings}
        input_ids = {row.id for row in (*case.facts, *case.artifacts)}
        rows = (*findings, *report.obligations, *report.evidence, *report.controls, *report.actions)
        if len({row.id for row in rows}) != len(rows):
            raise ValueError("Duplicate presentation identifiers")
        for group, field, valid_ids in (
            ((*report.obligations, *findings, *report.controls), "evidence_ids", evidence_ids),
            (findings, "obligation_ids", obligation_ids),
            (report.actions, "finding_ids", finding_ids),
        ):
            if any(set(getattr(row, field)) - valid_ids for row in group):
                raise ValueError(f"Unknown presentation reference in {field}")
        if any(row.input_ref and row.input_ref not in input_ids for row in report.evidence):
            raise ValueError("Unknown fictional input reference")
        return self


@cache
def load_reports() -> dict[str, Evaluation]:
    reports = {}
    for path in sorted(Path(__file__).with_name("data").glob("*.json")):
        report = Evaluation.model_validate_json(path.read_bytes())
        if path.stem != report.input.case_id or path.stem in reports:
            raise ValueError("Invalid demonstration report filename")
        reports[path.stem] = report
    return reports
