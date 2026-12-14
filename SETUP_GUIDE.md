# Как выложить профиль на GitHub (инструкция)

Чтобы этот `README.md` появился прямо на главной странице твоего GitHub-профиля, на GitHub нужно создать **специальный репозиторий с твоим точным ником** (`kelmspeed/kelmspeed`).

## 1. Создание репозитория на GitHub

1. Зайди на [github.com/new](https://github.com/new).
2. В поле **Repository name** впиши: `kelmspeed` (должно появиться зелёное сообщение *"You found a secret! kelmspeed/kelmspeed is a special repository..."*).
3. Выбери **Public**.
4. **Не ставь** галочки создания README/gitignore (у нас всё уже готово).
5. Нажми **Create repository**.

## 2. Загрузка файлов в репозиторий

Открой PowerShell в папке `C:\Users\57962\.gemini\antigravity\scratch\kelmspeed` и выполни:

```powershell
git init
git add .
git commit -m "feat: initial JZX100 Cresta profile README"
git branch -M main
git remote add origin https://github.com/kelmspeed/kelmspeed.git
git push -u origin main
```

После `git push` открой `https://github.com/kelmspeed` — профиль сразу обновится.

## 3. Настройка Bio и аватарки (для цельного стиля)

- **Аватарка:** чёрно-белый или тёмный контрастный кадр (например, силуэт/фара Cresta JZX100, ч/б портрет или минималистичный логотип).
- **Name:** `kelmspeed`
- **Bio:** `1C Developer & BSA Student | Python • SQL • DevOps | JZX100 Cresta`
- **Website / Socials:** можно добавить ссылку на Telegram `https://t.me/kelmmt07`.

## 4. (Опционально) Включить змейку коммитов

1. В репозитории `kelmspeed/kelmspeed` перейди во вкладку **Actions**.
2. Включи Workflows (если попросит), выбери **Generate Snake** → **Run workflow**.
3. Когда экшен завершится (появится ветка `output`), открой `README.md` и раскомментируй блок `Contribution Snake` в самом низу.

## 5. Как перегенерировать анимации

Если захочешь поменять текст на баннере, цвета или скорость анимаций:
- Баннер: `python scripts/generate_banner.py`
- 3D ASCII Cresta: `python scripts/generate_ascii_gif.py`
- Печатающийся текст: `python scripts/generate_typing_svg.py`
