# Technical Report skeleton (max 20 pages)

Fill each section, paste screenshots where marked `[SCREENSHOT]`, then export to PDF (e.g. `pandoc REPORT_TEMPLATE.md -o report.pdf`).

1. **Title page** - project title, names, roll numbers, course ENSP461, date.
2. **Problem statement** - manual deployments are slow and error-prone; teams need automated, secure, observable delivery. TaskFlow is the sample product.
3. **Objectives** - the 11 phases of the assignment (Git -> GitOps).
4. **Architecture** - insert `docs/architecture.png`, explain the release flow (see `docs/ARCHITECTURE.md`).
5. **Application** - features, the Smart Priority Engine (formula, quadrants), REST API table. [SCREENSHOT dashboard]
6. **Tools used** - table of tool, version, purpose.
7. **Implementation by phase** (1 page each): Git [SCREENSHOT graph], Jenkins [SCREENSHOT green pipeline], Docker, Kubernetes [SCREENSHOT scaling / rollout / rollback], Ansible [SCREENSHOT recap], Terraform [SCREENSHOT apply output], Monitoring [SCREENSHOT Grafana], Logging [SCREENSHOT Kibana], Security [SCREENSHOT SonarQube], Blue-Green, GitOps [SCREENSHOT ArgoCD].
8. **Results** - build time, test count/coverage, image size, rollout/rollback time, p95 latency under load, quality-gate status.
9. **Challenges** - (write your real ones: e.g. webhook reachability, Docker socket permissions, ES memory limits, ArgoCD vs blue-green drift -> `ignoreDifferences`).
10. **Future scope** - Helm chart, canary with Argo Rollouts, Sealed Secrets, CSRF protection, mobile push reminders, AI log analysis.
11. **Conclusion** and **References**.
