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
