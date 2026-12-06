
import asyncio
import sys
import json
import ollama

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from guardrails import validate_output

MODEL = "qwen3:4b"
MAX_STEPS = 5
ALLOWED_TOOLS = {"lookup_fee"}

SYSTEM_PROMPT = """
Du bist ein KI-Assistent einer fiktiven
Schweizer Stadtverwaltung.

Verwende lookup_fee bei Fragen zu Gebühren.
Erfinde keine Gebühren.
Bei mehreren Dienstleistungen frage jede einzeln ab.
Antworte kurz und auf Deutsch.
Alle Gebühren sind fiktive Testdaten.
"""


async def main():
    client = ollama.AsyncClient()

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            str(Path(__file__).with_name("mcp_server.py"))
        ]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()

            # 1. MCP Tool Discovery
            discovered = await session.list_tools()

            # 2. Tools für Ollama aufbereiten
            tools = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema
                    }
                }
                for tool in discovered.tools
                if tool.name in ALLOWED_TOOLS
            ]

            question = input("Deine Frage: ")

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": question
                }
            ]

            # 3. Agent Loop
            successful_tool_calls = 0

            for step in range(MAX_STEPS):

                print(f"\nAgent-Schritt {step + 1}")

                response = await client.chat(
                    model=MODEL,
                    messages=messages,
                    tools=tools,
                    think=False
                )

                messages.append(response.message)

                # 4. Finale Antwort
                if not response.message.tool_calls:
                    answer = response.message.content or ""
                    answer = answer.split("</think>")[-1].strip()

                    answer = validate_output(
                        answer,
                        successful_tool_calls
                    )

                    print("\nAssistent:", answer)
                    return

                # 5. Tool Calls ausführen
                for call in response.message.tool_calls:

                    name = call.function.name
                    arguments = call.function.arguments

                    print("Tool:", name)
                    print("Argumente:", arguments)

                    if name not in ALLOWED_TOOLS:
                        content = "Fehler: Tool nicht erlaubt."

                    else:
                        try:
                            result = await session.call_tool(
                                name,
                                arguments=arguments
                            )

                            if not result.isError:
                                successful_tool_calls += 1

                            content = json.dumps([
                                item.model_dump(mode="json")
                                for item in result.content
                            ], ensure_ascii=False)

                        except Exception:
                            content = "Fehler bei Tool-Ausführung."

                    print("Ergebnis:", content)

                    # 6. Tool Result an LLM zurückgeben
                    messages.append({
                        "role": "tool",
                        "tool_name": name,
                        "content": content
                    })

            print("Abbruch: Maximale Agent-Schritte erreicht.")


if __name__ == "__main__":
    asyncio.run(main())
