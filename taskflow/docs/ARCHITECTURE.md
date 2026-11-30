# Architecture

![architecture](architecture.png)

```mermaid
flowchart TD
    DEV[Developer] -->|git push| GH[GitHub]
    GH -->|webhook| JK[Jenkins]
    JK -->|pytest + coverage| T[Tests]
    JK -->|scan| SQ[SonarQube quality gate]
    JK -->|docker build| IMG[Docker image]
    IMG -->|Trivy scan| REG[(Docker Hub)]
    JK -->|bump image tag| GH
    GH -->|watched by| ARGO[ArgoCD]
    ARGO -->|sync| K8S[Kubernetes / k3s]
    JK -->|blue-green script| K8S
    TF[Terraform] -->|creates| VM[Cloud VM]
    AN[Ansible] -->|Docker + k3s + config| VM
    VM --- K8S
    K8S -->|/metrics| PROM[Prometheus] --> GRAF[Grafana]
    K8S -->|stdout logs| FL[Fluentd] --> ES[(Elasticsearch)] --> KB[Kibana]
    USER[End user] -->|Ingress| K8S
```

## Components

| Layer | Tool | Where |
|---|---|---|
| App | Flask + PostgreSQL | `app/` |
| Version control | Git / GitHub | whole repo |
| CI | Jenkins (`Jenkinsfile`) | `Jenkinsfile`, `jenkins/` |
| Containers | Docker, Compose | `app/Dockerfile`, `docker-compose*.yml` |
| Orchestration | Kubernetes (k3s) | `k8s/base/` |
| Config mgmt | Ansible | `ansible/` |
| IaC | Terraform (AWS, modules) | `terraform/` |
| Monitoring | Prometheus, Grafana, cAdvisor, node-exporter | `monitoring/` |
| Logging | Fluentd + Elasticsearch + Kibana | `logging/` |
| Security | SonarQube, Trivy, K8s Secrets, RBAC, non-root image | `sonar-project.properties`, `k8s/base/rbac.yaml` |
| Release strategy | Blue-Green | `scripts/blue_green_*.sh` |
| GitOps | ArgoCD | `gitops/argocd/` |

## The unique feature: Smart Priority Engine

Normal task managers make you re-sort tasks by hand. TaskFlow computes **urgency automatically from the due date**
(overdue = 5 ... no deadline = 1), combines it with the importance you choose (1-5) and:

* places each task in an **Eisenhower quadrant** (Do first / Schedule / Quick win / Later) - tasks migrate from
  *Schedule* to *Do first* by themselves as the deadline approaches;
* computes `priority_score = 2*importance + 3*urgency` and exposes `GET /api/next` ("what should I do right now?");
* has a **focus timer** that logs real working minutes per task.

These are also exported as **business metrics** to Prometheus (`taskflow_open_tasks{quadrant}`,
`taskflow_overdue_tasks`, `taskflow_focus_minutes_total`, ...), so the Grafana dashboard shows product health
next to CPU/memory - a nice demo of observability beyond infrastructure metrics.

## Data flow of a release

1. Push to `main` -> webhook triggers Jenkins.
2. Jenkins: test -> SonarQube gate -> build image -> Trivy -> push `user/taskflow:<build>-<sha>`.
3. Jenkins commits the new tag into `k8s/base/kustomization.yaml` (GitOps source of truth).
4. Jenkins runs the blue-green script: new version goes to the idle colour, smoke test `/health`, Service selector flips.
5. ArgoCD keeps everything else (config, RBAC, HPA...) in sync with Git and reverts manual drift.
