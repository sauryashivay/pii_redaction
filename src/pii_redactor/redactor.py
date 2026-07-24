from faker import Faker


class PiiRedactor:
    def __init__(self) -> None:
        Faker.seed(42)
        self.fake = Faker("en_IN")
        self.replacement_map: dict[tuple[str, str], str] = {}

    def get_replacement(
        self,
        entity_type: str,
        original: str,
    ) -> str:
        key = (
            entity_type,
            original.lower().strip(),
        )

        if key in self.replacement_map:
            return self.replacement_map[key]

        replacement = self.create_fake_value(entity_type)
        self.replacement_map[key] = replacement

        return replacement

    def create_fake_value(self, entity_type: str) -> str:
        if entity_type == "PERSON":
            return self.fake.name()

        if entity_type == "EMAIL":
            return self.fake.email()

        if entity_type == "PHONE":
            return (
                "+91 "
                + str(
                    self.fake.random_int(
                        min=6000000000,
                        max=9999999999,
                    )
                )
            )

        if entity_type == "COMPANY":
            return self.fake.company()

        if entity_type == "ADDRESS":
            return self.fake.address().replace("\n", ", ")

        if entity_type == "SSN":
            return self.fake.ssn()

        if entity_type == "CREDIT_CARD":
            return self.fake.credit_card_number()

        if entity_type == "DOB":
            return self.fake.date_of_birth(
                minimum_age=18,
                maximum_age=75,
            ).strftime("%d/%m/%Y")

        if entity_type == "IP_ADDRESS":
            return self.fake.ipv4()

        return "[REDACTED]"

    def redact(
        self,
        text: str,
        entities: list[dict],
    ) -> str:
        redacted_text = text

        for entity in sorted(
            entities,
            key=lambda item: item["start"],
            reverse=True,
        ):
            replacement = self.get_replacement(
                entity["type"],
                entity["text"],
            )

            redacted_text = (
                redacted_text[:entity["start"]]
                + replacement
                + redacted_text[entity["end"]:]
            )

        return redacted_text