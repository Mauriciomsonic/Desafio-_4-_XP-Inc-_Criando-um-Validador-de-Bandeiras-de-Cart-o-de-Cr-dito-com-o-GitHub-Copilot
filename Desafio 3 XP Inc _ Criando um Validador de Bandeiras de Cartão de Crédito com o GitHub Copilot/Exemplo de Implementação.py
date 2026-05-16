import logging
import re
from dataclasses import dataclass
from typing import Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


@dataclass
class ValidationResult:
    is_valid: bool
    brand: Optional[str]
    reason: str


class CreditCardValidator:
    def normalize_card_number(self, card_number: str) -> str:
        if not card_number:
            raise ValueError("Número do cartão não informado.")
        return re.sub(r"\D", "", card_number)

    def identify_brand(self, card_number: str) -> Optional[str]:
        if card_number.startswith("4"):
            return "Visa"
        if card_number.startswith(("51", "52", "53", "54", "55")):
            return "Mastercard"
        if card_number.startswith(("34", "37")):
            return "American Express"
        if card_number.startswith("6011") or card_number.startswith("65"):
            return "Discover"
        return None

    def luhn_check(self, card_number: str) -> bool:
        digits = [int(d) for d in card_number]
        checksum = 0
        parity = len(digits) % 2

        for index, digit in enumerate(digits):
            if index % 2 == parity:
                digit *= 2
                if digit > 9:
                    digit -= 9
            checksum += digit

        return checksum % 10 == 0

    def validate(self, card_number: str) -> ValidationResult:
        try:
            normalized = self.normalize_card_number(card_number)

            if len(normalized) < 13 or len(normalized) > 19:
                return ValidationResult(
                    is_valid=False,
                    brand=None,
                    reason="Comprimento inválido para cartão de crédito."
                )

            brand = self.identify_brand(normalized)
            if not brand:
                return ValidationResult(
                    is_valid=False,
                    brand=None,
                    reason="Bandeira não reconhecida."
                )

            if not self.luhn_check(normalized):
                return ValidationResult(
                    is_valid=False,
                    brand=brand,
                    reason="Falha na validação Luhn."
                )

            return ValidationResult(
                is_valid=True,
                brand=brand,
                reason="Cartão válido."
            )

        except Exception as exc:
            logging.exception("Erro inesperado durante a validação.")
            return ValidationResult(
                is_valid=False,
                brand=None,
                reason=f"Erro interno: {exc}"
            )


if __name__ == "__main__":
    validator = CreditCardValidator()
    sample_card = input("Digite o número do cartão: ")
    result = validator.validate(sample_card)

    print(f"Válido: {result.is_valid}")
    print(f"Bandeira: {result.brand}")
    print(f"Motivo: {result.reason}")
