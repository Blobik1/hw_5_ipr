# ДЗ 5. Поиск аудитории клуба через MCP

**Заявленный уровень — 10 баллов.** Контейнер работал на локальном ПК в Docker Desktop с Linux-контейнерами. Этот вариант указан в [условии](https://github.com/Nikfilk2030/missing_semester_hse_cs/tree/main/2026/amcs/year_1/hw_5) в строке «На 8».

| Проверка | Результат |
| --- | --- |
| Исходный сервер | Уведомление принято с HTTP 202. Инструмент `ping` вернул `pong` |
| Поиск на localhost | 4 теста из 4 пройдены. `orbit` → `Б-204`, `ORBIT` → `Клуб не найден` |
| Docker | Доступны оба инструмента. Порт опубликован на `127.0.0.1:8000` |
| Вопрос ассистенту | Для `rook` получена аудитория `А-112` за один вызов поиска |

[Как запустить](README.md) · [Код сервера](starter/server.py) · [Функция поиска](starter/tools.py) · [Журнал диалога](demo/session.jsonl)

## 4. Готовый инструмент на localhost

Исходный сервер запущен до добавления поиска. Среда проверки — Python 3.14.7, PowerShell 7.6.9, curl 8.19.0. Ключ `-i` выводит HTTP-статус и заголовки. Для удобства чтения в JSON ответов добавлены отступы. Значения `content-length` относятся к исходным телам ответов.

### 1. Согласование версии · `initialize`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"clubs-cli","version":"1.0"}}}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:00 GMT
server: uvicorn
content-type: application/json
content-length: 275

{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "capabilities": {
      "prompts": {
        "listChanged": false
      },
      "resources": {
        "listChanged": false,
        "subscribe": false
      },
      "tools": {
        "listChanged": false
      }
    },
    "protocolVersion": "2025-11-25",
    "serverInfo": {
      "name": "Клубное расписание",
      "version": "0.1.0"
    }
  }
}
```

Сервер подтвердил версию `2025-11-25`. В следующих запросах она передаётся в заголовке `MCP-Protocol-Version`.

### 2. Готовность клиента · `notifications/initialized`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","method":"notifications/initialized"}'
```

```http
HTTP/1.1 202 Accepted
date: Sat, 19 Dec 2026 09:11:00 GMT
server: uvicorn
content-type: application/json
content-length: 0
```

У уведомления нет `id`. Статус 202 подтверждает приём, а `content-length: 0` показывает, что тело ответа пустое.

### 3. Список инструментов · `tools/list`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:00 GMT
server: uvicorn
content-type: application/json
content-length: 334

{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      }
    ]
  }
}
```

**Как выбраны аргументы.** Для `ping` схема `inputSchema` задаёт объект. Список свойств `properties` пуст, поля `required` нет. Поэтому в `arguments` передан пустой объект `{}`.

### 4. Проверка связи · `tools/call`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ping","arguments":{}}}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:00 GMT
server: uvicorn
content-type: application/json
content-length: 131

{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "text": "pong",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "pong"
    }
  }
}
```

В поле `result.content[0].text` пришло `pong`. Идентификатор ответа совпадает с `id` вызова.

## 6. Поиск аудитории на localhost

В [tools.py](starter/tools.py) функция перебирает расписание и сравнивает `club_id` с помощью `==`. При совпадении она сразу возвращает `room`. Строка «Клуб не найден» возвращается после цикла, когда проверены все записи. В [server.py](starter/server.py) функция импортирована и зарегистрирована через `mcp.tool()(lookup_club_room)`.

### Тесты

Команда из каталога `starter` в окружении с установленными зависимостями и вывод тестов

```powershell
python -m unittest discover -s tests -v
```

```text
test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
test_ping (test_ping.PingTests.test_ping) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.000s

OK
```

### Регистрация в MCP

После перезапуска сервера повторены `initialize` и `notifications/initialized` из раздела 4. [Полный сеанс на localhost](demo/local.txt) содержит все пять обменов. Тесты вызывают Python-функции напрямую, поэтому регистрацию дополнительно проверяет запрос `tools/list`.

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:28 GMT
server: uvicorn
content-type: application/json
content-length: 767

{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {
            "club_id": {
              "title": "Club Id",
              "type": "string"
            }
          },
          "required": [
            "club_id"
          ],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

Для поиска в `required` указан `club_id`, а его тип в `properties` — `string`.

### Точное совпадение · `orbit`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:28 GMT
server: uvicorn
content-type: application/json
content-length: 135

{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

### Другой регистр · `ORBIT`

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:11:28 GMT
server: uvicorn
content-type: application/json
content-length: 175

{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "content": [
      {
        "text": "Клуб не найден",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Клуб не найден"
    }
  }
}
```

Оба вызова завершились с `isError: false`. Отсутствие записи — обычный результат поиска. Переводить идентификатор в нижний регистр нельзя, иначе оба запроса нашли бы одну и ту же запись.

## 8. Сервер в Docker

[Dockerfile](starter/Dockerfile) копирует зависимости отдельно от кода, чтобы при изменении функции поиска Docker мог повторно использовать слой с установленными пакетами.

```dockerfile
FROM python:3.14-slim
WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY server.py tools.py schedule.json ./
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "8000"]
```

### Сборка и запуск из каталога `starter`

```powershell
docker build -t hw5-clubs:1 .
docker run --rm -d --name hw5-clubs -p 127.0.0.1:8000:8000 hw5-clubs:1
```

Идентификатор запущенного контейнера

```text
f9de6b733f42b87a06bdcd31965922c8aa0d361fde03ce5f1cf2a7de4ffe17d1
```

Внутри контейнера сервер слушает `0.0.0.0:8000`. Параметр `-p 127.0.0.1:8000:8000` публикует порт только на петлевом интерфейсе компьютера. Перед запуском контейнера локальный процесс Python остановлен.

### Проверка в одном сеансе

```powershell
docker ps --filter name=hw5-clubs
```

```text
CONTAINER ID   IMAGE         COMMAND                  CREATED         STATUS         PORTS                      NAMES
f9de6b733f42   hw5-clubs:1   "python server.py --…"   4 seconds ago   Up 3 seconds   127.0.0.1:8000->8000/tcp   hw5-clubs
```

[Полный вывод сеанса с командами](demo/docker.txt) включает `docker ps`, согласование версии, уведомление, список и вызов. Ниже приведены ответы на те же запросы `tools/list` и `tools/call`, что и в разделе 6.

**Список инструментов**

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:12:35 GMT
server: uvicorn
content-type: application/json
content-length: 767

{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "description": "Проверить связь с сервером",
        "inputSchema": {
          "properties": {},
          "type": "object",
          "title": "pingArguments"
        },
        "name": "ping",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "pingOutput"
        }
      },
      {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {
            "club_id": {
              "title": "Club Id",
              "type": "string"
            }
          },
          "required": [
            "club_id"
          ],
          "type": "object",
          "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {
            "result": {
              "title": "Result",
              "type": "string"
            }
          },
          "required": [
            "result"
          ],
          "type": "object",
          "title": "lookup_club_roomOutput"
        }
      }
    ]
  }
}
```

**Вызов поиска для `orbit`**

```powershell
curl.exe -sS -i http://127.0.0.1:8000/mcp `
  -H 'Content-Type: application/json' `
  -H 'Accept: application/json, text/event-stream' `
  -H 'MCP-Protocol-Version: 2025-11-25' `
  --data '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
```

```http
HTTP/1.1 200 OK
date: Sat, 19 Dec 2026 09:12:35 GMT
server: uvicorn
content-type: application/json
content-length: 135

{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "content": [
      {
        "text": "Б-204",
        "type": "text"
      }
    ],
    "isError": false,
    "structuredContent": {
      "result": "Б-204"
    }
  }
}
```

## 10. Вопрос ассистенту

**Ассистент — OpenAI Codex.** В этом диалоге Codex работал с сервером через [терминальный клиент](demo/client.py) на Python с `mcp.Client` из пакета `mcp==2.3.0`. Клиент подключился к тому же контейнеру по Streamable HTTP на `http://127.0.0.1:8000/mcp`. Версия протокола — `2025-11-25`.

Клиент вывел в терминал схемы из `tools/list`. Codex выбрал инструмент и передал его имя и аргументы через стандартный ввод. Клиент отправил вызов серверу, показал результат и записал ответ Codex. В [журнале сеанса](demo/session.jsonl) есть время каждого шага в UTC.

**Вопрос пользователя**

> В какой аудитории собирается клуб rook?

**Вызов `tools/call`**

```json
{
  "name": "lookup_club_room",
  "arguments": {
    "club_id": "rook"
  }
}
```

**Результат MCP-клиента**

```json
{
  "content": [
    {
      "type": "text",
      "text": "А-112"
    }
  ],
  "structuredContent": {
    "result": "А-112"
  },
  "isError": false,
  "resultType": "complete"
}
```

**Ответ ассистента**

> Клуб rook собирается в аудитории А-112.

После диалога выполнена команда `docker stop hw5-clubs`. При запуске был указан флаг `--rm`, поэтому Docker удалил остановленный контейнер.
