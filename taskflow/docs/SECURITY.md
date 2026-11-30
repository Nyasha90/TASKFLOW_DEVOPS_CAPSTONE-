# Security measures (Phase 9)

| Requirement | Implementation |
|---|---|
| SonarQube code analysis | `sonar-project.properties`, stages *SonarQube Analysis* + *Quality Gate* in `Jenkinsfile` |
| Secret management | no secrets in code; `.env` git-ignored; K8s `Secret` consumed via `secretKeyRef`; Jenkins Credentials store; passwords hashed with PBKDF2 (Werkzeug) |
| Secure Docker images | multi-stage build, slim base, non-root UID 10001, no dev dependencies, HEALTHCHECK, `.dockerignore`, Trivy scan fails build on HIGH/CRITICAL |
| RBAC | `k8s/base/rbac.yaml`: read-only developer role, least-privilege `jenkins-deployer`, pod ServiceAccount without API token |
| Secure credentials in Jenkins | `credentials()` / `withCredentials` only - never echoed or hard-coded |
| Extra hardening | pod `securityContext` (non-root, read-only rootfs, drop ALL capabilities, seccomp), NetworkPolicy for DB, namespace Pod Security labels, Terraform: encrypted EBS, IMDSv2, restricted SSH CIDR, Ansible: UFW + SSH hardening |

## Known limitations (be honest in the report)
* `k8s/base/secret.yaml` holds *demo* values in Git so the lab works end-to-end. In production use Sealed Secrets, SOPS or External Secrets.
* Forms have no CSRF token (JSON API relies on `SameSite=Lax` cookies); add Flask-WTF/CSRF protection as future work.
* Jenkins container mounts the Docker socket (lab convenience) - use rootless agents / Kaniko in production.
