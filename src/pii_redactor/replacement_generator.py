from datetime import date

from faker import Faker


class ReplacementGenerator:
    """Generate stable synthetic replacements for detected PII."""

    def __init__(self, seed: int = 42) -> None:
        Faker.seed(seed)
        self.fake = Faker("en_IN")
        self.replacements: dict[tuple[str, str], str] = {}

    def generate(
        self,
        entity_type: str,
        original_value: str,
    ) -> str:
        key = (
            entity_type,
            original_value.strip().casefold(),
        )

        if key not in self.replacements:
            self.replacements[key] = self._create_value(entity_type)

        return self.replacements[key]

    def _create_value(self, entity_type: str) -> str:
        generators = {
            "PERSON": self.fake.name,
            "EMAIL_ADDRESS": self.fake.email,
            "PHONE_NUMBER": self._generate_phone,
            "COMPANY": self.fake.company,
            "LOCATION": self.fake.address,
            "PHYSICAL_ADDRESS": self.fake.address,
            "US_SSN": self.fake.ssn,
            "CREDIT_CARD": self.fake.credit_card_number,
            "DATE_OF_BIRTH": self._generate_birth_date,
            "IP_ADDRESS": self.fake.ipv4,
        }

        generator = generators.get(entity_type)

        if generator is None:
            return "[REDACTED]"

        return str(generator())

    def _generate_phone(self) -> str:
        first_digit = self.fake.random_element(
            elements=("6", "7", "8", "9")
        )

        remaining_digits = self.fake.random_number(
            digits=9,
            fix_len=True,
        )

        return f"+91 {first_digit}{remaining_digits}"

    def _generate_birth_date(self) -> str:
        fake_date: date = self.fake.date_of_birth(
            minimum_age=18,
            maximum_age=75,
        )

        return fake_date.strftime("%d/%m/%Y")