# Rubric -> evidence map (100 marks)

| Component | Marks | Evidence in this repo |
|---|---|---|
| Application development | 15 | `app/` login, CRUD, DB, responsive UI, REST API, error handling, smart-priority engine, tests |
| Git repository management | 10 | `git log --graph --all`, branches `feature/*`, merges, resolved conflict, `scripts/git_workflow_demo.sh` |
| Jenkins CI/CD | 10 | `Jenkinsfile` (build, test, package, auto-trigger on push) |
| Docker | 10 | `app/Dockerfile`, `docker-compose.yml` |
| Kubernetes | 15 | `k8s/base/*` (Deployment, Service, ConfigMap, Secret, PV/PVC, HPA, Ingress) + scaling / rolling update / rollback in `DEMO_GUIDE.md` |
| Ansible | 10 | `ansible/playbooks/{docker,kubernetes,deploy_app,configure}.yml`, `site.yml` |
| Terraform | 10 | `terraform/` variables, outputs, 2 modules, inventory hand-over |
| Monitoring & logging | 5 | `monitoring/`, `logging/` |
| Security | 5 | `docs/SECURITY.md` |
| GitOps / deployment strategy | 5 | `gitops/argocd/application.yaml`, `scripts/blue_green_*.sh` |
| Documentation | 3 | `README.md`, `docs/` |
| Demonstration | 2 | record screen following `docs/DEMO_GUIDE.md` (10-15 min) |

**Bonus (up to 10)**: Kubernetes Ingress, Auto Scaling (HPA), unit-test coverage reports, CI security scanning (Trivy),
automated quality gate, business-metric dashboards, multi-environment Terraform, (optional) Slack notification line in Jenkinsfile.
