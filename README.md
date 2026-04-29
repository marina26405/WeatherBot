# WeatherBot

WeatherBot - це Telegram-бот для перегляду погоди в містах України.
Користувач може отримати поточну погоду, оформити щоденну підписку
на прогноз і скасувати активну підписку.

## Функціонал

- реєстрація користувача після команди `/start`;
- перегляд поточної погоди для вибраного міста України;
- створення підписки на щоденне повідомлення з погодою;
- введення власного часу розсилки у форматі `ГГ:ХХ`;
- перегляд активних підписок користувача;
- скасування активної підписки;
- збереження користувачів, міст, погоди та підписок у SQLite;
- автоматична перевірка підписок через планувальник.

## Структура проєкту

```text
WeatherBot/
├── api/
│   └── weather_api.py
├── database/
│   ├── constants.py
│   └── db.py
├── handlers/
│   ├── base_handler.py
│   ├── common.py
│   ├── menu_handler.py
│   ├── subscription_handler.py
│   └── weather_handler.py
├── keyboards/
│   └── menu_keyboard.py
├── services/
│   ├── scheduler_service.py
│   ├── subscription_service.py
│   └── weather_service.py
├── tests/
├── utils/
│   └── messages.py
├── app.py
├── config.py
├── requirements.txt
└── README.md