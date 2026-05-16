import csv
import json
import logging
import sqlite3
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional, Dict, Any, Union


# ============================================================
# CONFIGURAÇÃO DE LOGS
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# ============================================================
# MODELO DE DADOS
# ============================================================

@dataclass
class CreditApplicant:
    """
    Representa os dados de um solicitante de crédito.
    """
    applicant_id: str
    name: str
    age: int
    monthly_income: float
    requested_amount: float
    credit_score: int
    employment_years: float
    debt_to_income_ratio: float
    past_default: bool


@dataclass
class CreditDecision:
    """
    Representa o resultado da análise de crédito.
    """
    applicant_id: str
    name: str
    approved: bool
    risk_score: float
    decision_reason: str
    details: Dict[str, Any]


# ============================================================
# EXCEÇÕES PERSONALIZADAS
# ============================================================

class DataValidationError(Exception):
    """Erro disparado quando os dados do solicitante são inválidos."""
    pass


class DataSourceError(Exception):
    """Erro disparado quando há falha na leitura da fonte de dados."""
    pass


# ============================================================
# VALIDAÇÃO
# ============================================================

class ApplicantValidator:
    """
    Responsável por validar os dados do solicitante.
    """

    @staticmethod
    def validate(applicant: CreditApplicant) -> None:
        if not applicant.applicant_id.strip():
            raise DataValidationError("O campo 'applicant_id' não pode estar vazio.")

        if not applicant.name.strip():
            raise DataValidationError("O campo 'name' não pode estar vazio.")

        if applicant.age < 18 or applicant.age > 100:
            raise DataValidationError("A idade deve estar entre 18 e 100 anos.")

        if applicant.monthly_income <= 0:
            raise DataValidationError("A renda mensal deve ser maior que zero.")

        if applicant.requested_amount <= 0:
            raise DataValidationError("O valor solicitado deve ser maior que zero.")

        if applicant.credit_score < 0 or applicant.credit_score > 1000:
            raise DataValidationError("O credit_score deve estar entre 0 e 1000.")

        if applicant.employment_years < 0:
            raise DataValidationError("Os anos de emprego não podem ser negativos.")

        if applicant.debt_to_income_ratio < 0 or applicant.debt_to_income_ratio > 1:
            raise DataValidationError("O debt_to_income_ratio deve estar entre 0 e 1.")

        if not isinstance(applicant.past_default, bool):
            raise DataValidationError("O campo 'past_default' deve ser booleano.")


# ============================================================
# LEITURA DE DADOS
# ============================================================

class CreditDataLoader:
    """
    Carrega dados de solicitantes a partir de CSV ou SQLite.
    """

    @staticmethod
    def load_from_csv(file_path: str) -> List[CreditApplicant]:
        path = Path(file_path)

        if not path.exists():
            raise DataSourceError(f"Arquivo CSV não encontrado: {file_path}")

        applicants: List[CreditApplicant] = []

        try:
            with path.open(mode="r", encoding="utf-8", newline="") as csv_file:
                reader = csv.DictReader(csv_file)

                required_fields = {
                    "applicant_id",
                    "name",
                    "age",
                    "monthly_income",
                    "requested_amount",
                    "credit_score",
                    "employment_years",
                    "debt_to_income_ratio",
                    "past_default"
                }

                if not required_fields.issubset(set(reader.fieldnames or [])):
                    missing = required_fields - set(reader.fieldnames or [])
                    raise DataValidationError(
                        f"CSV inválido. Campos obrigatórios ausentes: {', '.join(sorted(missing))}"
                    )

                for row in reader:
                    applicant = CreditDataLoader._row_to_applicant(row)
                    ApplicantValidator.validate(applicant)
                    applicants.append(applicant)

            logger.info("Carregados %d solicitantes a partir do CSV.", len(applicants))
            return applicants

        except (csv.Error, ValueError, KeyError) as exc:
            raise DataSourceError(f"Falha ao processar CSV: {exc}") from exc

    @staticmethod
    def load_from_sqlite(db_path: str, table_name: str = "credit_applicants") -> List[CreditApplicant]:
        path = Path(db_path)

        if not path.exists():
            raise DataSourceError(f"Banco SQLite não encontrado: {db_path}")

        applicants: List[CreditApplicant] = []

        try:
            connection = sqlite3.connect(str(path))
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()

            query = f"SELECT * FROM {table_name}"
            rows = cursor.execute(query).fetchall()

            for row in rows:
                applicant = CreditApplicant(
                    applicant_id=str(row["applicant_id"]),
                    name=str(row["name"]),
                    age=int(row["age"]),
                    monthly_income=float(row["monthly_income"]),
                    requested_amount=float(row["requested_amount"]),
                    credit_score=int(row["credit_score"]),
                    employment_years=float(row["employment_years"]),
                    debt_to_income_ratio=float(row["debt_to_income_ratio"]),
                    past_default=bool(row["past_default"])
                )
                ApplicantValidator.validate(applicant)
                applicants.append(applicant)

            connection.close()
            logger.info("Carregados %d solicitantes do SQLite.", len(applicants))
            return applicants

        except sqlite3.Error as exc:
            raise DataSourceError(f"Falha ao acessar banco SQLite: {exc}") from exc

    @staticmethod
    def _row_to_applicant(row: Dict[str, str]) -> CreditApplicant:
        return CreditApplicant(
            applicant_id=row["applicant_id"].strip(),
            name=row["name"].strip(),
            age=int(row["age"]),
            monthly_income=float(row["monthly_income"]),
            requested_amount=float(row["requested_amount"]),
            credit_score=int(row["credit_score"]),
            employment_years=float(row["employment_years"]),
            debt_to_income_ratio=float(row["debt_to_income_ratio"]),
            past_default=row["past_default"].strip().lower() in {"true", "1", "yes", "sim"}
        )


# ============================================================
# MOTOR DE ANÁLISE DE CRÉDITO
# ============================================================

class CreditScoringEngine:
    """
    Calcula score de risco e define decisão com base em regras de negócio.
    """

    @staticmethod
    def evaluate(applicant: CreditApplicant) -> CreditDecision:
        """
        Retorna uma decisão de crédito com score e justificativa.
        """
        risk_score = 0.0
        reasons = []

        # Regra 1: score de crédito
        if applicant.credit_score >= 750:
            risk_score -= 20
        elif applicant.credit_score >= 650:
            risk_score += 0
        elif applicant.credit_score >= 550:
            risk_score += 20
            reasons.append("Score de crédito moderado.")
        else:
            risk_score += 40
            reasons.append("Score de crédito baixo.")

        # Regra 2: comprometimento de renda
        if applicant.debt_to_income_ratio <= 0.30:
            risk_score -= 15
        elif applicant.debt_to_income_ratio <= 0.40:
            risk_score += 5
        elif applicant.debt_to_income_ratio <= 0.50:
            risk_score += 20
            reasons.append("Comprometimento de renda elevado.")
        else:
            risk_score += 40
            reasons.append("Comprometimento de renda muito alto.")

        # Regra 3: histórico de inadimplência
        if applicant.past_default:
            risk_score += 50
            reasons.append("Histórico de inadimplência identificado.")

        # Regra 4: renda em relação ao valor solicitado
        income_ratio = applicant.requested_amount / applicant.monthly_income
        if income_ratio <= 2:
            risk_score -= 10
        elif income_ratio <= 5:
            risk_score += 10
        else:
            risk_score += 30
            reasons.append("Valor solicitado desproporcional à renda.")

        # Regra 5: estabilidade profissional
        if applicant.employment_years >= 5:
            risk_score -= 10
        elif applicant.employment_years >= 2:
            risk_score += 0
        else:
            risk_score += 15
            reasons.append("Baixa estabilidade profissional.")

        # Regra 6: faixa etária
        if applicant.age < 21:
            risk_score += 10
            reasons.append("Idade abaixo da faixa ideal para concessão.")

        # Decisão final
        approved = risk_score < 40 and not applicant.past_default and applicant.credit_score >= 600

        if approved:
            if not reasons:
                reasons.append("Perfil compatível com a política de crédito.")
            decision_reason = "Aprovado: " + " ".join(reasons)
        else:
            if not reasons:
                reasons.append("Perfil não atende aos critérios mínimos de crédito.")
            decision_reason = "Reprovado: " + " ".join(reasons)

        details = {
            "credit_score": applicant.credit_score,
            "debt_to_income_ratio": applicant.debt_to_income_ratio,
            "income_ratio": round(income_ratio, 2),
            "employment_years": applicant.employment_years,
            "past_default": applicant.past_default
        }

        return CreditDecision(
            applicant_id=applicant.applicant_id,
            name=applicant.name,
            approved=approved,
            risk_score=round(risk_score, 2),
            decision_reason=decision_reason,
            details=details
        )


# ============================================================
# RELATÓRIO
# ============================================================

class CreditReportGenerator:
    """
    Gera relatórios em formato JSON.
    """

    @staticmethod
    def generate_report(decisions: List[CreditDecision], output_path: Optional[str] = None) -> str:
        report_data = {
            "total_applicants": len(decisions),
            "approved_count": sum(1 for d in decisions if d.approved),
            "rejected_count": sum(1 for d in decisions if not d.approved),
            "decisions": [asdict(decision) for decision in decisions]
        }

        report_json = json.dumps(report_data, ensure_ascii=False, indent=4)

        if output_path:
            try:
                with open(output_path, "w", encoding="utf-8") as report_file:
                    report_file.write(report_json)
                logger.info("Relatório salvo em: %s", output_path)
            except OSError as exc:
                raise DataSourceError(f"Falha ao salvar relatório: {exc}") from exc

        return report_json


# ============================================================
# ORQUESTRADOR PRINCIPAL
# ============================================================

class CreditApprovalSystem:
    """
    Coordena carregamento, validação, análise e geração de relatório.
    """

    def __init__(self, data_source_type: str, source_path: str):
        self.data_source_type = data_source_type.lower()
        self.source_path = source_path

    def run(self) -> str:
        try:
            applicants = self._load_applicants()
            decisions = [CreditScoringEngine.evaluate(applicant) for applicant in applicants]
            report = CreditReportGenerator.generate_report(decisions, output_path="credit_report.json")
            logger.info("Processamento concluído com sucesso.")
            return report

        except (DataValidationError, DataSourceError) as exc:
            logger.error("Erro no sistema de crédito: %s", exc)
            return json.dumps({
                "status": "error",
                "message": str(exc)
            }, ensure_ascii=False, indent=4)

        except Exception as exc:
            logger.exception("Erro inesperado no sistema: %s", exc)
            return json.dumps({
                "status": "error",
                "message": "Ocorreu um erro inesperado durante o processamento."
            }, ensure_ascii=False, indent=4)

    def _load_applicants(self) -> List[CreditApplicant]:
        if self.data_source_type == "csv":
            return CreditDataLoader.load_from_csv(self.source_path)
        elif self.data_source_type == "sqlite":
            return CreditDataLoader.load_from_sqlite(self.source_path)
        else:
            raise DataSourceError("Fonte de dados inválida. Use 'csv' ou 'sqlite'.")


# ============================================================
# EXEMPLO DE USO
# ============================================================

def main() -> None:
    """
    Exemplo de execução:
    - source_type: "csv" ou "sqlite"
    - source_path: caminho do arquivo CSV ou banco SQLite
    """
    system = CreditApprovalSystem(
        data_source_type="csv",
        source_path="solicitantes_credito.csv"
    )

    result = system.run()
    print(result)


if __name__ == "__main__":
    main()
