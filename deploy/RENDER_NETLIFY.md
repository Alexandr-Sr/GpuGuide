Render + Netlify (DNS) — быстрый рабочий план

Коротко
- Хостинг бекенда: Render (быстро, простая интеграция из GitHub). Render поддерживает Docker и Procfile.
- DNS/домен: Netlify DNS — использовать Netlify как DNS-провайдера и направить домен на Render сервис.

Что я добавил в репо
- `Dockerfile` — контейнер для сервиса (порт 8080). Подходит для Render Docker / Cloud Run.
- `Procfile` — команда запуска `gunicorn` (поддерживается Render Web Service).

Шаги (предполагается, что код в GitHub)

1) Запушьте репозиторий на GitHub
- Если ещё не сделали:
  ```bash
  git init
  git add .
  git commit -m "Initial"
  git branch -M main
  git remote add origin git@github.com:<your>/<repo>.git
  git push -u origin main
  ```

2) Создайте Web Service на Render
- Зарегистрируйтесь/войдите в https://render.com
- New -> Web Service -> Connect a repository (GitHub)
- Branch: `main`
- Environment: `Docker` (if you want Dockerfile) or `Python` (use build & start commands).
- If using Docker: Render will build the `Dockerfile` and run container on port 8080.
- If using `Python` (non-docker): Build command `pip install -r requirements.txt`, Start command `gunicorn run:app -w 4 -b 0.0.0.0:$PORT`.

3) Настройте переменные окружения в Render (Environment)
- `FLASK_SECRET` — секрет Flask
- `DATABASE_URL` — рекомендуется Postgres (Render предоставляет managed Postgres)
- `JWT_SECRET` — JWT secret
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `OAUTH_REDIRECT_URI` (если нужны OAuth)

4) (Опционально) Подключите Postgres на Render или используйте managed Postgres
- Render позволяет добавить managed Postgres и даст `DATABASE_URL`.
- В настройках приложения укажите полученный `DATABASE_URL`.

5) Тестируйте приложение на предоставленном Render домене
- Render выдаст URL вида `your-app.onrender.com` и автоматически настроит HTTPS.

6) Используйте Netlify как DNS провайдера (если хотите управлять доменом через Netlify)
- Зарегистрируйте домен (или переместите DNS) в Netlify (https://app.netlify.com/domains)
- В Netlify -> Domains -> Add or register domain -> укажите домен.
- В настройках DNS Netlify добавьте запись CNAME или A, указывающую на Render:
  - Если Render даёт CNAME (например `your-app.onrender.com`), добавьте CNAME `www` -> `your-app.onrender.com`.
  - Для корня домена (example.com) используйте A record, указанный Render (если есть), либо используйте ALIAS/ANAME у регистратора; проще: в Netlify вы можете настроить `www` как CNAME и сделать редирект с корня.
- После настройки DNS, в Render в настройках custom domain добавьте ваш домен (например `www.example.com`) — Render проверит DNS и выпустит TLS.

Важно: Netlify сам по себе не хостит Flask‑бекенд. Мы используем Netlify только как DNS/домен.

Примечание по HTTPS
- Render сам обычно выдаёт Let's Encrypt сертификат для кастомного домена.
- Если вы используете Netlify DNS + Render хостинг, SSL для домена в Render будет работать.

Если хотите, могу сделать за вас
- Подготовить `render.yaml` (инфраструктура как код) для автоматического создания Web Service и Postgres (потребует API token Render).
- Создать `Dockerfile` (уже добавил) и подготовить GitHub Actions CI для автоматического пуша образа.

Следующие шаги от вас
1) Скажите, есть ли у вас GitHub репозиторий? Если нет, я подскажу команды и помогу подготовить.
2) Укажите домен, который хотите использовать (например `example.com`).
3) Сообщите, хотите ли, чтобы я подготовил `render.yaml` или скрипт для автоматизации.

Если нужно — могу пошагово описать интерфейс Render/Netlify и что нажимать.