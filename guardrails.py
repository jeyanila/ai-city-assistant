
MAX_INPUT_LENGTH = 1000

ALLOWED_SERVICES = {
    "wohnsitzummeldung",
    "parkkarte",
    "wohnsitzbescheinigung"
}


def validate_input(question: str) -> None:
    """Validate user input."""

    if not question.strip():
        raise ValueError("Die Eingabe ist leer.")

    if len(question) > MAX_INPUT_LENGTH:
        raise ValueError("Die Eingabe ist zu lang.")


def validate_tool_call(name: str, arguments: dict) -> None:
    """Validate tool name and arguments."""

    if name != "lookup_fee":
        raise ValueError("Tool nicht erlaubt.")

    if not isinstance(arguments, dict):
        raise ValueError("Ungültige Argumente.")

    if set(arguments) != {"service"}:
        raise ValueError("Unerwartete Parameter.")

    service = arguments["service"]

    if not isinstance(service, str):
        raise ValueError("Ungültiger Datentyp.")

    if service.strip().lower() not in ALLOWED_SERVICES:
        raise ValueError("Dienstleistung nicht verfügbar.")


def validate_output(
    answer: str,
    successful_tool_calls: int
) -> str:
    """Reject answers without successful tool calls."""

    if successful_tool_calls == 0:
        return (
            "Ich kann diese Anfrage nicht anhand "
            "unserer verfügbaren Daten beantworten."
        )

    return answer
