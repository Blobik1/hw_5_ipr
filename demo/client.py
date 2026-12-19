"""MCP-клиент для ассистента, у которого есть доступ к терминалу."""

import argparse
import asyncio
import json
from datetime import datetime, timezone

from mcp import Client


URL = "http://127.0.0.1:8000/mcp"


async def chat(question, log):
    def record(event, data):
        entry = {"time": datetime.now(timezone.utc).isoformat(), "event": event, "data": data}
        line = json.dumps(entry, ensure_ascii=False)
        print(line, flush=True)
        if log:
            print(line, file=log, flush=True)

    record("user", question)
    async with Client(URL, mode="legacy") as client:
        record("connected", {"url": URL, "protocol": client.protocol_version})
        tools = await client.list_tools()
        record("tools/list", tools.model_dump(mode="json", by_alias=True, exclude_none=True))

        # Ассистент видит схемы в терминале и передаёт выбранный вызов через stdin.
        request = json.loads(input('Вызов в формате {"name": "...", "arguments": {...}} > '))
        record("tools/call", request)
        result = await client.call_tool(request["name"], request["arguments"])
        record("result", result.model_dump(mode="json", by_alias=True, exclude_none=True))

    record("assistant", input("Ответ ассистента > "))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--log", help="Новый файл для записи сеанса в формате JSON Lines")
    args = parser.parse_args()
    if args.log:
        with open(args.log, "x", encoding="utf-8") as file:
            asyncio.run(chat(args.question, file))
    else:
        asyncio.run(chat(args.question, None))
