## 2026-12-09 · stage-02-docker
Моя попытка: спутал код/образ/Dockerfile.
Забыл про:
- requirements.txt  # зависимости Python
- .dockerignore     # исключения при сборке
- docker-compose.yml    # количество контейнеров 
Мой вывод после разбора:
- код (app.py) = ингредиенты
- Dockerfile = рецепт (листок)
- образ = готовый торт (хранится в Docker Hub)
- контейнер = запущенный торт
- количество контейнеров = compose/k8s, НЕ Dockerfile
Dockerfile и app.py лежат в app/.
И вообще всё лежит там кроме docker-compose.yml 

## 2026-12-09 · Серты / Velero / DR / basicAuth

Моя попытка: путал источник лимита, Helm-секрет с CRD, что такое Secret; забыл basicAuth.

Мой вывод после разбора:
- Rate-limit: 5 сертов / 168ч на набор доменов — лимит **Let's Encrypt** (не Reg.ru).
- Фантом после restore = **Helm-release секрет** (sh.helm.release.*). Helm подумал «установлено» → upgrade без CRD → ошибка.
- **CRD** = Custom Resource Definition (новые типы в k8s: Prometheus, Certificate).
- **Secret** = объект для чувствительных данных (пароли/ключи/серты), base64, не шифрование. ConfigMap = несекретное.
- Восстанавливать: уникальное (данные БД, серты, пароли). НЕ восстанавливать: авто-генерируемое (Helm-состояние, токены).
- DR (GitOps): terraform + весь плейбук + **velero restore данных**. Манифесты из Git (ArgoCD selfHeal откатит восстановленные).
- basicAuth Prometheus: **Secret** (пропуска) → **Middleware** (охранник) → **Ingress** (дверь+TLS+охранник).
- Серты: cert-manager продлит сам за 30 дней; TLS-кэш обновлять вручную после продления.

📅 Пока что мало понимания с секретами, фантомом, CRD, нужно разобрать конкретные файлы, в том числе в Velero бэкапе, чтобы не путаться в восстановлении
Напомнить basicAuth Prometheus - тоже по файлам

====================================


