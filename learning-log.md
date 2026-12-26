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


## 2026-12-10 · stage-03-kubernetes

Моя попытка: оркестратор/дирижёр ✅, 3 папки ✅, values ✅. Ошибки: манифест=контейнер, manifests/="старые", main.yaml.

Мой вывод после разбора:
- k8s = оркестратор (дирижёр): replicas, self-healing, reconciliation.
- Манифест ≠ контейнер! Контейнеры создаёт только Deployment/Pod. Service/ConfigMap/Secret/Ingress — обвязка (сеть/конфиг/секрет/маршрут).
- stage-03: devops-app-chart/ (Chart.yaml + values.yaml + templates/), manifests/ (GitOps: ArgoCD App, Image Updater, ClusterIssuer), old/ (старые plain), examples/ (.example шаблоны секретов).
- Helm: templates (трафарет) + values (значения) + Chart.yaml (паспорт) → рендер → манифесты → k8s.
- Система: control plane (API/etcd/scheduler/controller) + nodes (kubelet/containerd/kube-proxy). Цикл: желаемое (etcd) → реальность (reconciliation).
- examples/git-creds-secret = GitHub PAT для ArgoCD (read) + Image Updater (write commits). Один файл.

=======================================

## 2026-12-11

🎮 Одна метафора: MMO-сервер
k8s = игровой сервер. 
Под = твой персонаж. 
Манифест = заявка «каким должен быть персонаж».

🔐 Secret = запечатанный конверт в инвентаре
У персонажа в инвентаре два типа записок:
ConfigMap = открытая записка: «текст приветствия 🚀». Все могут читать.
Secret = запечатанный конверт: «пароль от БД». Помечен «секретно», но конверт прозрачный (base64) — кто дотянулся, тот прочтёт.
При старте сервер вкладывает их персонажу в руки (env-переменные): WELCOME_MESSAGE из записки, DB_PASSWORD из конверта.

👻 Фантом = старый автосейв
Helm = установщик модов, который после установки пишет автосейв: «я поставил мониторинг, вот состояние» → это и есть секрет sh.helm.release.v1.monitoring.v1.

🧩 CRD = мод, добавляющий новый тип предмета
Базовая игра знает: меч (Pod), щит (Service), казарма (Deployment). Мод (CRD) добавляет новый тип предмета: «Сертификат», «Прометей», «Приложение».
CRD = файл мода (описание нового типа).
CR = конкретный предмет этого типа (твой devops-app-tls — предмет типа Certificate).
Velero backup = полный сейв игрового мира (все объекты + прогресс). В S3 лежит: backups/ (описания), kopia/ (данные томов), restores/.

Инсайт: при переустановке игры системные файлы ставятся заново, а твой прогресс — только из сейва. Velero = сейв прогресса.

Игра (k8s) + моды (CRD) → здания (Pod/Certificate/Prometheus)
Установщик (Helm) пишет журнал (фантом-секрет)
Сундуки (Secret) = пароли/серты; записки (ConfigMap) = настройки
Облачный save (Velero) = бэкап; грузим прогресс, не журнал
Охранник (basicAuth) = Secret+Middleware+Ingress на двери

========================================

## 2026-12-14 · stage-04-gitops-monitoring

Моя попытка: петля/ArgoCD/манифесты ✅. Забыл CI vs CD, git-creds vs repo-creds, содержимое stage-04.

Мой вывод:
- CI = GitHub Actions (сборка+тест+пуш образа). CD = ArgoCD (деплой). Image Updater = мост: следит за Docker Hub, пишет тег в values.yaml.
- Петля: push → CI → Docker Hub → Image Updater → values.yaml → ArgoCD → rolling update.
- git-creds = Secret(PAT) для ArgoCD(read)+Updater(write), основной. repo-creds = шаблон по URL, не использовали.
- Реальные: manifests/*-LOCAL.yaml (gitignored); шаблоны: examples/*.example.
- stage-04/all_manifests.yaml = legacy-бандл мониторинга (дашборды Grafana), заменён helm (stage-08).

# · stage-05-cloud (Terraform)

Моя попытка: Terraform ✅, multi-cloud ✅, managed vs self-managed ✅. Ошибки: state=инструкция (нет), provider=поставщик (неточно).

Мой вывод:
- Terraform = IaC: код → инфраструктура, переносимо.
- provider = плагин-адаптер к API облака (openstack/yandex/aws), не сам поставщик.
- config (.tf) = чертёж (желаемое). state (.tfstate) = опись построенного (реальное, ID/IP). Terraform: config vs state → plan → apply.
- stage-05-cloud-* = эксперименты с Managed K8s в разных облаках (меняли из-за проблем с ресурсами).
- stage-05 = Managed (мастер — сервис провайдера). stage-07 = self-managed (1 мастер + 2 воркера, всё сам).


## 2026-12-15 · stage-06 (Ansible/k3s)

Моя попытка: почти всё ✅. Мелочь: мастер=server, воркеры=agent (не «агент на всех»).

Мой вывод:
- Ansible = автоматизация настройки ГОТОВЫХ серверов (tasks в playbook, адреса из inventory). Terraform создаёт, Ansible настраивает.
- k3s: мастер = SERVER (control plane), воркеры = AGENT, join по node-token.
- self-managed: больше ответственности/опыта; managed не вышел из-за ресурсов.
- бинарник k3s качаем локально (GitHub blocked из облака) → копируем Ansible → обход ограничений.
- Структура: local-install/k3s-install-local.yml (текущий), ansible/k3s-install.yml (старый) + inventory.ini (gitignored) + argocd-password.yml (- ArgoCD пароль: подход = локальный файл (~/argocd-admin-password-local.txt), НЕ vault.
  Достаём авто-генерируемый: kubectl get secret argocd-initial-admin-secret -n argocd -o jsonpath='{.data.password}' | base64 -d.
- ansible/argocd-password.yml (vault) = legacy, не используется → удалить/архив.)

## 2026-12-15 · stage-07-terraform-selectel
- flavor = тариф сервера (vCPU/RAM).
- direct-ip = просто публичный IP; floating-nat = приватная сеть + router/NAT (общий egress) + floating IP (вход). Для малого проекта direct-ip достаточно.
- inventory: local_file + templatefile(inventory.ini.tpl, {ip из ресурсов}) → пишет ansible/inventory.ini. Мост Terraform→Ansible.
- зеркало: ~/.terraformrc (CLI-конфиг, не в репо), network_mirror → terraform-mirror.selectel.ru.
- Файлы: main.tf (ресурсы), providers.tf (провайдеры), variables.tf (объявления), inventory.ini.tpl (шаблон), terraform.tfvars (значения, gitignored).


## 2026-12-19 · stage-02-docker (spacing)
Dockerfile(рецепт/инструкция для сборки образа) внутри app/; requirements = install; 
Не забыть: .dockerignore(внутри app/) + docker-compose.yml (снаружи).

## 2026-12-19 · stage-08-monitoring
- Prometheus: метрики + правила → алерты в Alertmanager → email. Grafana: дашборды.
- Алерты: Yandex «пароль приложения» (SMTP) → values-alerting-secret.yaml (gitignored): smtp_smarthost smtp.yandex.ru:465 + auth + route/receiver email.
- Файлы: values.yaml (настройки stack), values-alerting-secret.yaml (SMTP), fast-alerts.yaml (PrometheusRule for:30s), grafana-ingress.yaml, prometheus-ingress.yaml (basicAuth), service-monitoring.yaml (scrape/blackbox), prometheus-users (gitignored).
- Чартов нет — upstream kube-prometheus-stack + наши values/манифесты.


## 2026-12-24 · stage-09-logging
- Роли: Alloy = СБОРЩИК (DaemonSet, читает логи подов + метки → шлёт в Loki). Loki = ХРАНИЛИЩЕ. Grafana = просмотр (datasource Loki, НЕ плагин).
- Поток: Поды → Alloy → Loki → Grafana (Explore, LogQL).
- Аналогия: курьер (Alloy) → склад (Loki) → витрина (Grafana).
- LogQL: {namespace="default"} |= "error".
- Файлы: alloy-values.yaml (сборщик), loki-values.yaml (хранилище). Чарты upstream.
Перепутал Alloy и Loki - наоборот первый собирает, а второй хранит логи

## 2026-12-24 · stage-10-backup (Velero)
- Velero = бэкап на уровне k8s: РЕСУРСЫ (манифесты объектов) + ДАННЫЕ томов (PVC через node-agent/Kopia). НЕ disk-snapshot.
- Schedule: daily 3am (0 3 * * *), TTL 720h. S3 Selectel, s3creds (gitignored).
- restore: velero restore create --from-backup <name>. Кластер должен exist.
- Не восстанавливать служебное (Helm-секрет=фантом, токены); восстанавливать уникальное (данные/серты/пароли). GitOps: манифесты из Git, данные из Velero.
- НАХОДКА: stage-10 не в репо → закоммитить schedule.yaml + s3creds.example.
Восстанавливать из Velero нужно мебель, еду, аксессуары и тд - по аналогии с домом
По факту это данные, сертификаты, пароли и т.п.

## 2026-12-25 · stage-02 (spacing #3): ядро + вся петля ✅. Пробел: requirements.txt/.dockerignore/docker-compose.yml.
Якорь: повар(app.py)+рецепт(Dockerfile)+список покупок(requirements)+мусор-фильтр(.dockerignore); compose снаружи.
Повар (app.py) готовит по рецепту (Dockerfile) со списком покупок (requirements.txt) и не кладёт мусор в коробку (.dockerignore). А дома пробует блюдо через локальный запуск (docker-compose.yml).


## 2026-12-25 · stage-03 (spacing): механизм Helm ✅, структура перепутана.
Якорь-фабрика: Chart.yaml=ПАСПОРТ, values.yaml=ПУЛЬТ (оба в КОРНЕ); templates/=ФОРМЫ (deployment/service/configmap/secret/ingress). Нет main.yaml.
Deployment=контейнеры (deployment.yaml, postgres-deployment.yaml); ConfigMap/Service/Ingress/Secret=нет. Ingress-ресурс≠controller(traefik).

Верная структура:
devops-app-chart/            ← ФАБРИКА
├── Chart.yaml               ← ПАСПОРТ (имя, версия). НЕ шаблон!
├── values.yaml              ← ПУЛЬТ НАСТРОЕК (что редактируешь)
└── templates/               ← ФОРМЫ (трафареты)
    ├── deployment.yaml      → контейнеры
    ├── service.yaml         → сеть
    ├── configmap.yaml       → конфиг
    ├── secret.yaml          → секреты
    └── ingress.yaml         → маршрут

## manifests/ — 4 группы (chunking): 
1 GitOps-доставка (argocd-application, cert-manager-application, image-updater, updater-configmap, argocd-ingress)
2 Ключи (git-creds-secret=основной, argocd-repo-creds=не исп.)
3 HTTPS (letsencrypt-issuer=ClusterIssuer)
4 Postgres (deployment/pvc/service)
Нарратив: «GitOps доставляет приложение (гр.1), для этого нужны ключи от Git (гр.2), HTTPS даёт issuer (гр.3), а данные хранит Postgres (гр.4)».
Мнемоника: Доставка+Ключи+HTTPS+БД.

Более подробно:
argocd-application.yaml - ArgoCD деплоит наше приложение из Git
cert-manager-application.yaml - ArgoCD деплоит cert-manager из Git
image-updater.yaml - следит за Docker Hub → пишет новый тег
updater-configmap.yaml - настройки Image Updater
argocd-ingress.yaml - вход в UI ArgoCD (дашборд)

## Законы обучения:
1 Retrieval (извлекай) 2 Spacing (интервалы) 3 Interleaving (чередуй) 4 Self-explanation (объясни без книги) 5 Chunking (группируй)
+ Feedback/гиперкоррекция, Analogies/dual-coding, Elaboration (почему/как), Sleep, Metacognition (уверенность).
Использую: 1,2,4,5 + feedback/analogies/sleep. Усилить: 3 (чередовать) + metacognition (пометки уверенности).
