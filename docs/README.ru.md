# gemini-pro-mcp

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-muzaqil555-gemini-pro-mcp-9fbbde11/badge.svg)](https://www.tensorblock.co/mcp/servers/github-muzaqil555-gemini-pro-mcp-9fbbde11)

[English](../README.md) · [Türkçe](README.tr.md) · **Русский** · [Azərbaycanca](README.az.md)

**Ваша подписка Google AI Pro внутри Claude Code, Gemini CLI, Antigravity, Cursor, Codex, Claude Desktop и Windsurf.** Gemini 4 Argon, Deep Research, видео во Flow, Gemini Notebooks, Jules и всё остальное, за что вы уже платите, — до 36 инструментов MCP. Настраивается одной командой.

Отправьте своему агенту одно сообщение:

> Установи https://github.com/Muzaqil555/gemini-pro-mcp здесь.

Для первого ревью войдите в аккаунт Google AI Pro или Ultra через `agy` и отправьте агенту сообщение:

> Спроси Gemini: что произойдёт с бесплатным заказом, если заменить в Python проверку `if price is None` на `if not price`? Предложи тест на этот случай.

Новое условие отклоняет заказ с нулевой ценой. Тест должен проверять, что такая цена допустима.

[Команда установки для вашего клиента и 30-секундная демонстрация ревью](../README.md#try-it-in-your-coding-agent)

<p align="center"><img src="demo.gif" alt="Демо: одна фраза в Claude Code превращается в двухминутное видео об одном дне в Баку, созданное в Google Flow на кредиты плана AI Pro" width="720"></p>

<p align="center"><img src="demo.svg" alt="Демо: doctor проверяет установку, Claude просит Gemini сделать код-ревью и узнаёт остаток кредитов Flow" width="900"></p>

```bash
uvx gemini-pro-mcp setup
```

Перезапустите клиент и попросите его вызвать `google_pro_benefits` и назвать инструмент для проверки локального файла. Этот первый вызов работает без интернета и API-ключа.

Если проект вам пригодился, ⭐ поможет другим пользователям AI Pro его найти.

## Зачем

- **Никаких отдельных счетов за Gemini.** `gemini_ask`, `gemini_research` и `gemini_code` работают через Antigravity CLI в пределах лимитов вашего плана AI Pro, а не через платный API-ключ.
- **Весь план, а не только чат.** Deep Research, Google Flow (видео любой длины и все инструменты Flow), Gemini Notebooks (Audio Overview, тесты, слайды), AI Mode, Jules и приложение Gemini.
- **Второй мозг для вашего код-агента.** Claude или Codex могут попросить у Gemini ревью кода, веб-исследование с источниками или правку, не выходя из сессии.
- **Одна команда для установки, одна для проверки.** `setup` добавляет сервер во все найденные клиенты. `doctor` показывает, что работает, и подсказывает, как исправить остальное.
- **Безопасно по умолчанию.** Gemini читает файлы в песочнице и ничего не меняет, пока не вызван `gemini_code`. Платные вызовы сначала спрашивают разрешение. Браузерные инструменты выключены, пока вы их не включите, а сервер никогда не видит ваш пароль Google.

Попросите агента, например:

> *«Узнай мнение Gemini о `src/auth.py`.»*
> *«Изучи, что изменилось во Flutter 3.47, с источниками.»*
> *«Сделай на мои кредиты Flow двухминутное видео о путешествии лисы по заснеженному лесу.»*
> *«Положи эти три PDF в Gemini Notebook и сделай Audio Overview.»*

## Установка

1. Установите [uv](https://docs.astral.sh/uv/).
2. Для инструментов Gemini установите [Antigravity CLI](https://antigravity.google), один раз запустите `agy` и войдите с аккаунтом Google AI Pro.
3. Выполните:

```bash
uvx gemini-pro-mcp setup
```

`setup` находит на компьютере Claude Code, Codex, Antigravity CLI и Gemini CLI, добавляет сервер в каждый из них и проверяет, что работает. Затем перезапустите клиенты.

- `--browser` — также включает инструменты Flow, приложения Gemini, AI Mode и Notebooks. После этого один раз выполните `uvx gemini-pro-mcp flow-login` и войдите в Google в открывшемся окне.
- `--auto-approve` — платные инструменты работают без подтверждения.
- `--dry-run` — показывает изменения, ничего не меняя.

Проверить позже:

```bash
uvx --from "gemini-pro-mcp[flow]" gemini-pro-mcp doctor --flow
```

Для медиа-инструментов (`video_generate`, `image_generate`) нужен API-ключ из [Google AI Studio](https://aistudio.google.com/apikey). Запишите его в `~/.config/gemini-pro-mcp/.env` как `GEMINI_API_KEY=...`.

## Подробнее

Все инструменты, цены, настройки и раздел о Flow — в [README на английском](../README.md). Хотите помочь — загляните в [CONTRIBUTING.md](../CONTRIBUTING.md) и задачи с меткой [`good first issue`](https://github.com/Muzaqil555/gemini-pro-mcp/labels/good%20first%20issue). Вопросы — в [Discussions](https://github.com/Muzaqil555/gemini-pro-mcp/discussions).

Это независимый проект с открытым исходным кодом, не связанный с Google или Anthropic. Инструменты Flow автоматизируют сайт Google, что может противоречить условиям использования Google. Используйте на свой риск. Лицензия: [MIT](../LICENSE).
