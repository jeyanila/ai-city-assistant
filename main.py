
import json
import ollama

from tools import get_service_fee

MODEL = "qwen3:4b"

messages = [
    {
        "role": "system",
        "content": (
            "Du bist ein KI-Assistent einer fiktiven "
            "Schweizer Stadtverwaltung. "
            "Verwende get_service_fee bei Fragen zu Gebühren. "
            "Erfinde keine Preise. "
            "Antworte kurz und auf Deutsch."
        )
    },
    {
        "role": "user",
        "content": input("Deine Frage: ")
    }
]

# 1. Anfrage an das Sprachmodell
response = ollama.chat(
    model=MODEL,
    messages=messages,
    tools=[get_service_fee],
    think=False
)

messages.append(response.message)

# 2. Prüfen, ob das Modell ein Tool aufrufen möchte
for call in response.message.tool_calls or []:

    name = call.function.name
    arguments = call.function.arguments

    print("Tool:", name)
    print("Argumente:", arguments)

    # 3. Tool ausführen
    if name == "get_service_fee":
        result = get_service_fee(**arguments)
    else:
        result = {"error": "Unbekanntes Tool"}

    print("Tool-Ergebnis:", result)

    # 4. Ergebnis dem Gespräch hinzufügen
    messages.append({
        "role": "tool",
        "tool_name": name,
        "content": json.dumps(result)
    })

# 5. Finale Antwort generieren
if response.message.tool_calls:
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        think=False
    )

print("\nAssistent:", response.message.content)
