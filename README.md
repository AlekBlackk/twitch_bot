# Twitch IRC Presence Bot

Небольшой Python-бот для поддержания присутствия в чатах Twitch через IRC. Он устанавливает TLS-соединение с Twitch IRC, авторизуется, подключается к одному или нескольким каналам и остаётся в них.

## Что делает бот

- Подключается к Twitch IRC по TLS.
- Отправляет команды `PASS` и `NICK` для авторизации.
- Подключается ко всем каналам из `TWITCH_CHANNELS`; имена можно указывать с `#` или без него.
- Отвечает `PONG` на серверные сообщения `PING`, чтобы соединение оставалось активным.
- При закрытии соединения или другой ошибке ждёт `RECONNECT_DELAY` секунд и подключается повторно.
- Остальные IRC-сообщения игнорирует: бот не обрабатывает и не отправляет сообщения чата.

## Требования

- Python 3

Внешние Python-пакеты не требуются: используются только модули стандартной библиотеки.

## Настройка

Скопируйте шаблон конфигурации и укажите свои значения:

```powershell
Copy-Item .env.example .env
```

```env
TWITCH_SERVER=irc.chat.twitch.tv
TWITCH_PORT=6697
TWITCH_NICK=your_bot_login
TWITCH_TOKEN=oauth:your_token
TWITCH_CHANNELS=channel_one,channel_two
RECONNECT_DELAY=15
```

| Переменная | Назначение | Значение по умолчанию |
| --- | --- | --- |
| `TWITCH_SERVER` | Адрес IRC-сервера Twitch | `irc.chat.twitch.tv` |
| `TWITCH_PORT` | Порт TLS-соединения | `6697` |
| `TWITCH_NICK` | Логин Twitch-аккаунта бота | Нет, обязательна |
| `TWITCH_TOKEN` | OAuth-токен для IRC; должен начинаться с `oauth:` | Нет, обязательна |
| `TWITCH_CHANNELS` | Список каналов через запятую | Нет, обязательна |
| `RECONNECT_DELAY` | Пауза перед повторным подключением, в секундах | `15` |


## Запуск

`bot.py` получает настройки из переменных окружения и не загружает `.env` самостоятельно. В PowerShell можно безопасно загрузить строки формата `KEY=VALUE` из `.env` в окружение текущего процесса, а затем запустить бота:

```powershell
Get-Content .env | ForEach-Object {
    if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') {
        Set-Item -Path "Env:$($matches[1])" -Value $matches[2]
    }
}
python bot.py
```

При отсутствии `TWITCH_NICK`, `TWITCH_CHANNELS` или корректного `TWITCH_TOKEN` программа завершится с ошибкой.

## Структура проекта

```text
tw-script/
├── .env.example     # шаблон настроек
├── .gitignore       # исключает засекреченные и служебные файлы
├── bot.py           # Twitch IRC-бот
└── .env             # локальные переменные окружения 
```
