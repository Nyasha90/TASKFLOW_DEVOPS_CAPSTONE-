# TaskFlow - End-to-End DevOps Pipeline for a Cloud-Native Task Manager

Capstone project for **ENSP461 - DevOps & Automation Lab** (B.Tech CSE, Sem VII).

TaskFlow is a Flask + PostgreSQL task manager with a **Smart Priority Engine**: urgency is calculated automatically from
due dates and every task is placed in an Eisenhower quadrant (*Do first / Schedule / Quick win / Later*), with a focus
timer and business metrics exported to Prometheus. Around it sits a complete DevOps toolchain covering all 11 phases of the assignment.

![architecture](docs/architecture.png)

## Repository layout
```
app/              Flask application, tests, Dockerfile                      (Phase 0, 3)
Jenkinsfile       CI pipeline: test -> Sonar -> build -> Trivy -> push -> GitOps bump -> blue-green   (2, 9)
jenkins/          Jenkins + SonarQube containers
docker-compose*.yml  app+db, monitoring profile, logging overlay           (3, 7, 8)
k8s/base/         Deployment, Service, ConfigMap, Secret, PV/PVC, HPA, Ingress, RBAC, NetworkPolicy   (4)
ansible/          Docker, Kubernetes (k3s), app deployment, configuration playbooks                   (5)
terraform/        AWS server via modules, variables, outputs, Ansible inventory hand-over             (6)
monitoring/       Prometheus, alert rules, Grafana dashboard, kube-prometheus-stack values            (7)
logging/          Fluentd -> Elasticsearch -> Kibana (compose + Kubernetes)                           (8)
scripts/          blue-green deploy/rollback, git workflow demo                                       (1, 10)
gitops/argocd/    ArgoCD Application                                                                  (11)
docs/             architecture, demo guide, security notes, report skeleton, rubric checklist
```

## Quick start (5 minutes, only Docker needed)
```bash
cp .env.example .env            # set POSTGRES_PASSWORD, SECRET_KEY
docker compose up -d --build    # http://localhost:5000  (register an account first)
docker compose --profile monitoring up -d   # Grafana http://localhost:3000, Prometheus :9090
```
Run tests: `cd app && pip install -r requirements-dev.txt && pytest --cov=taskflow`

## REST API (login session cookie required)
| Method | Path | Purpose |
|---|---|---|
| GET/POST | `/api/tasks` | list (sorted by priority) / create |
| GET/PUT/DELETE | `/api/tasks/<id>` | read / update / delete |
| POST | `/api/tasks/<id>/complete` | mark done |
| POST | `/api/tasks/<id>/focus` | log focus minutes `{"minutes": 25}` |
| GET | `/api/next` | smart pick - what to work on now |
| GET | `/api/stats` | totals, overdue, completion rate, quadrants |
| GET | `/health`, `/metrics` | probes and Prometheus metrics |

## Before you push to GitHub
1. `grep -rn "YOUR_" .` and replace Docker Hub / GitHub usernames.
2. Change every `change-me...` password; never commit `.env`.
3. Follow [`docs/DEMO_GUIDE.md`](docs/DEMO_GUIDE.md) phase by phase, take screenshots, fill [`docs/REPORT_TEMPLATE.md`](docs/REPORT_TEMPLATE.md).
4. Rubric mapping: [`docs/CHECKLIST.md`](docs/CHECKLIST.md).
