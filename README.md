# 🚀 Self-Managed k3s GitOps Platform

Production-grade платформа на облаке Selectel: инфраструктура как код, автоматический bootstrap кластера, непрерывная доставка (GitOps), наблюдаемость и алертинг. Всё поднимается **с нуля двумя командами**.

## 🏗️ Архитектура

```mermaid
flowchart TB
    Dev[Developer] -->|git push| AppRepo[(GitHub: app)]
    AppRepo -->|CI build| GHA[GitHub Actions]
    GHA -->|push image| DH[(Docker Hub)]

    subgraph IaC[Infrastructure as Code]
        TF[Terraform] -->|provision| VMs[Selectel: 1 master + 2 workers]
        ANS[Ansible] -->|bootstrap| K3S[k3s cluster]
    end

    subgraph Cluster[k3s cluster]
        IU[ArgoCD Image Updater] -->|update tag| Manifests[(GitHub: manifests)]
        Manifests -->|sync| ARGO[ArgoCD]
        ARGO -->|deploy| APP[App pods]
        TR[Traefik Ingress] --> APP
        TR --> ARGOUI[ArgoCD UI]
        TR --> GRAF[Grafana]
        CM[cert-manager] -->|TLS| LE[Let's Encrypt]
        PROM[Prometheus] --> GRAF
        PROM --> AM[Alertmanager]
        BB[Blackbox Exporter] -->|probe_success| PROM
        ALLOY[Alloy] -->|logs| LOKI[Loki]
        LOKI --> GRAF
        VELERO[Velero]
    end

    DH -.->|watch new tags| IU
    VMs --> Cluster
    AM -->|email| MAIL[Inbox]
    VELERO -->|backup| S3[(Selectel S3)]
    User[User] -->|HTTPS| TR
```

## 🧰 Стек

| Слой | Инструмент |
|------|-----------|
| Облако | Selectel (OpenStack), прямые публичные IP |
| Инфраструктура | Terraform |
| Конфигурация | Ansible |
| Оркестрация | k3s (Kubernetes) |
| GitOps | ArgoCD + Image Updater |
| CI | GitHub Actions |
| Реестр | Docker Hub |
| Ingress + TLS | Traefik + cert-manager (Let's Encrypt) |
| Наблюдаемость | Prometheus + Grafana |
| Алертинг | Alertmanager → email (SMTP) |
| Авто-рестарт | Stakater Reloader |
| Логирование | Loki + Grafana Alloy |
| Бэкапы | Velero → Selectel S3 |

## 🔄 Как работает GitOps-петля

1. Разработчик пушит код в **app-репозиторий**.
2. **GitHub Actions** собирает Docker-образ и пушит в **Docker Hub**.
3. **ArgoCD Image Updater** видит новый тег → обновляет манифест в **manifests-репозитории**.
4. **ArgoCD** синхронизирует манифест → деплоит новую версию.
5. **Reloader** перезапускает поды при изменении ConfigMap/Secret.
6. **cert-manager** выдаёт TLS, **Traefik** маршрутизирует HTTPS.

## ⚡ Быстрый старт

```bash
# 1. Инфраструктура
cd stage-07-terraform-selectel/direct-ip
terraform apply

# 2. Обновить DNS (app/argocd/grafana → IP мастера)

# 3. Кластер + весь стек
cd stage-06-self-managed-k3s/local-install
ansible-playbook -i ../ansible/inventory.ini k3s-install-local.yml
```

Результат: app / argocd / grafana по HTTPS, мониторинг и алерты на почту.

## 📊 Наблюдаемость

- **Grafana**: готовые дашборды Kubernetes (CPU/RAM/сеть по нодам и подам).
- **Prometheus**: сбор метрик + правила алертов.
- **Alertmanager**: уведомления на email (FIRING/RESOLVED).

## 🧠 Инженерные задачи, которые пришлось решить

- Блокировка registry.terraform.io в РФ → официальное зеркало Selectel.
- Блокировка GitHub на серверах → локальное скачивание бинарника k3s + копирование через Ansible.
- DNS-кэш с суточным TTL ронял выпуск сертификатов → CoreDNS на свежие публичные резолверы.
- Grafana 13 (bleeding edge) не стартовала → пин стабильной 12.0.0.
- Каскадный отказ при 2 ГБ воркерах → анализ RAM vs CPU, подъём памяти.
- Telegram заблокирован с серверов → алертинг через email SMTP.
- Асинхронное создание ресурсов оператором → циклы ожидания в плейбуке.

## 📁 Структура

```
stage-02-docker/           # Исходный код приложения + Dockerfile
stage-03-kubernetes/       # Манифесты + Helm-чарт приложения
stage-06-self-managed-k3s/ # Ansible: bootstrap кластера
stage-07-terraform-selectel/
  ├── direct-ip/           # Лёгкий вариант (прямые IP)
  └── floating-nat/        # Продвинутый (роутер + NAT)
stage-08-monitoring/       # Prometheus + Grafana + Alertmanager
stage-09-logging/          # Loki + Alloy (централизованные логи)
stage-10-backup/           # Резервное копирование (Velero)
```

## 📸 Скриншоты

### APP — Главная страница
![App](docs/images/app.png)

### ArgoCD — GitOps деплой
![ArgoCD](docs/images/argocd.png)

### Grafana — Мониторинг кластера
![Grafana](docs/images/grafana.png)

## 🔗 Мониторинг доступности сервисов и ссылок

Проверка доступности через **Blackbox Exporter** («щуп») + быстрые алерты на почту.

- **Blackbox Exporter** проверяет URL (app / argocd / grafana) изнутри кластера.
- **Prometheus** собирает метрику `probe_success` (1 = жив, 0 = мёртв).
- **Быстрые правила** (`for: 30s` вместо дефолтных 15m): `UrlDown`, `AppDeploymentDown`, `NodeDiskAlmostFull`, `NodeHighMemory`.
- **Alertmanager** шлёт **HTML-письма** (🔴 АВАРИЯ / 🟢 ВОССТАНОВЛЕНО) с кнопками на Grafana/ArgoCD.

> Нюанс: статус таргета «UP» = доступность щупа; здоровье сайта — в метрике `probe_success`.

### Скриншоты
![Blackbox targets](docs/images/blackbox-targets.png)
![Alert email](docs/images/alert-email.png)

### Реализация
- Scrape-конфиг с relabeling (`additionalScrapeConfigs`) — классический подход Prometheus.
- Альтернатива, которую тоже знаю: operator-native **Probe CRD** (GitOps через ArgoCD).

## 📚 Централизованное логирование (Loki + Alloy)

Логи всех подов собираются в Loki и доступны в Grafana рядом с метриками — единое окно для расследования инцидентов.

- **Loki** — хранилище логов (single-binary, filesystem, retention 24h).
- **Grafana Alloy** — сборщик (DaemonSet на каждой ноде): читает логи подов, навешивает метки (namespace/pod/container) через relabeling, шлёт в Loki.
- **Grafana** — Explore → datasource Loki → запросы LogQL.

### Примеры запросов (LogQL)
- `{namespace="default"}` — все логи namespace.
- `{namespace="default"} |= "error"` — фильтр по подстроке.
- `{app="app"}` — логи конкретного приложения.

### Скриншот
![Grafana Logs](docs/images/grafana-logs.png)

## 💾 Резервное копирование (Velero)

Бэкапы ресурсов кластера и данных PVC во внешнее S3 (Selectel). Ежедневно в 03:00, хранение 7 дней.

- **Velero server + node-agent (Kopia)** → Selectel S3.
- **Восстановление:** IaC поднимает кластер → `velero restore` возвращает данные.
- IaC = скелет (инфраструктура), Velero = данные (то, чего нет в Git).

### Скриншоты
![Velero backup](docs/images/velero-backup.png)
![Velero backup](docs/images/velero-table.png)
