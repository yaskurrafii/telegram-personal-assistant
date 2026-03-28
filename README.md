# Telegram Personal Assistant Bot

A personal assistant Telegram bot powered by Google Gemini AI. Features AI chat, reminders, notes/to-do lists, and expense tracking, all stored in MongoDB and deployable with Docker.

## Features

- **AI Chat** -- Send any message and get an intelligent response from Google Gemini with conversation memory
- **Reminders** -- Schedule reminders with natural time formats (`30m`, `2h`, `2026-03-29 14:00`)
- **Notes & To-Do** -- Save quick notes and manage a to-do list with completion tracking
- **Expense Tracking** -- Log expenses by category and get monthly spending summaries

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- A **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey)

## Quick Start

1. **Clone the repository**

   ```bash
   git clone https://github.com/your-username/telegram-personal-assistant.git
   cd telegram-personal-assistant
   ```

2. **Create your `.env` file**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and fill in your tokens:

   ```
   TELEGRAM_BOT_TOKEN=your-telegram-bot-token
   GEMINI_API_KEY=your-gemini-api-key
   ```

3. **Run with Docker Compose**

   ```bash
   docker compose up -d --build
   ```

4. **Open Telegram**, find your bot, and send `/start`.

## Running Without Docker

If you prefer to run locally (requires a running MongoDB instance):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set environment variables
export TELEGRAM_BOT_TOKEN=your-token
export GEMINI_API_KEY=your-key
export MONGODB_URI=mongodb://localhost:27017

python -m bot.main
```

## Environment Variables

| Variable             | Description                          | Default                    |
|----------------------|--------------------------------------|----------------------------|
| `TELEGRAM_BOT_TOKEN` | Bot token from BotFather            | *(required)*               |
| `GEMINI_API_KEY`     | Google Gemini API key               | *(required)*               |
| `MONGODB_URI`        | MongoDB connection string           | `mongodb://mongo:27017`    |
| `MONGODB_DB_NAME`    | Database name                       | `personal_assistant`       |

## Bot Commands

### General
| Command   | Description                        |
|-----------|------------------------------------|
| `/start`  | Welcome message and command list   |
| `/help`   | Show all available commands        |

### AI Chat
| Command   | Description                        |
|-----------|------------------------------------|
| *(text)*  | Send any message for an AI reply   |
| `/clear`  | Reset conversation history         |

### Reminders
| Command                     | Description                     |
|-----------------------------|---------------------------------|
| `/remind <time> <message>`  | Set a reminder                  |
| `/reminders`                | List active reminders           |
| `/delreminder <id>`         | Cancel a reminder               |

Time formats: `30m`, `2h`, `1d`, `2h30m`, `2026-03-29T14:00`, `2026-03-29 14:00`

### Notes & To-Do
| Command          | Description                  |
|------------------|------------------------------|
| `/note <text>`   | Save a note                  |
| `/notes`         | List all notes               |
| `/delnote <id>`  | Delete a note                |
| `/todo <text>`   | Add a to-do item             |
| `/todos`         | List all to-do items         |
| `/done <id>`     | Mark a to-do as completed    |

### Expense Tracking
| Command                                    | Description                        |
|--------------------------------------------|------------------------------------|
| `/expense <amount> <category> <desc>`      | Log an expense                     |
| `/expenses`                                | List recent expenses               |
| `/summary`                                 | Current month spending by category |
| `/summary <YYYY-MM>`                       | Specific month summary             |

## Project Structure

```
bot/
├── main.py              # Entry point
├── config.py            # Settings via pydantic-settings
├── database.py          # MongoDB connection
├── handlers/
│   ├── start.py         # /start, /help
│   ├── chat.py          # AI chat with Gemini
│   ├── reminders.py     # /remind, /reminders, /delreminder
│   ├── notes.py         # /note, /notes, /delnote, /todo, /todos, /done
│   └── expenses.py      # /expense, /expenses, /summary
└── services/
    ├── gemini.py        # Gemini API wrapper
    ├── reminder.py      # Scheduler logic
    └── expense.py       # Expense aggregation
```

## License

MIT
