# Demo guide - commands per phase

Replace `YOUR_DOCKERHUB_USER` / `YOUR_GITHUB_USER` first (`grep -rn YOUR_ .`).

## Phase 0 - Run the app locally / tests
```bash
cd app && pip install -r requirements-dev.txt && pytest --cov=taskflow
```

## Phase 1 - Git
```bash
git log --oneline --graph --all          # branches, merges, conflict resolution already in history
bash scripts/git_workflow_demo.sh        # re-play a branch/merge/conflict demo in a throw-away repo
```

## Phase 2 - Jenkins
```bash
docker compose -f jenkins/docker-compose.jenkins.yml up -d --build
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```
1. Unlock Jenkins -> install suggested plugins (the image already has the extras).
2. *Credentials*: `dockerhub-creds` (user/pass), `github-creds` (user + PAT), `kubeconfig` (secret file), `sonar-token` (secret text).
3. *Manage Jenkins -> System*: add SonarQube server named **sonarqube** (`http://sonarqube:9000`, token). *Tools*: SonarQube Scanner named **sonar-scanner**.
4. New Item -> **Multibranch Pipeline** -> GitHub repo. GitHub repo -> Settings -> Webhooks -> `http://<jenkins-host>:8080/github-webhook/`.
5. `git commit --allow-empty -m "trigger" && git push` -> pipeline starts by itself.

## Phase 3 - Docker
```bash
cp .env.example .env && nano .env
docker compose up -d --build            # http://localhost:5000
docker compose ps && docker compose logs -f app
```

## Phase 4 - Kubernetes
```bash
kubectl apply -k k8s/base
kubectl -n taskflow get all,pv,pvc,cm,secret
kubectl -n taskflow scale deployment/taskflow-blue --replicas=5                 # scaling
kubectl -n taskflow set image deployment/taskflow-blue taskflow=docker.io/YOUR_DOCKERHUB_USER/taskflow:<new-tag>   # rolling update
kubectl -n taskflow rollout status deployment/taskflow-blue
kubectl -n taskflow rollout history deployment/taskflow-blue
kubectl -n taskflow rollout undo deployment/taskflow-blue                       # rollback
```
(Delete the HPA first if you want to hold a manual replica count: `kubectl -n taskflow delete hpa taskflow-blue`.)

## Phase 5 + 6 - Terraform then Ansible
```bash
cd terraform && cp terraform.tfvars.example terraform.tfvars
terraform init && terraform validate && terraform plan && terraform apply   # writes ansible/inventory/hosts.ini
cd ../ansible && ansible-galaxy collection install -r requirements.yml
ansible all -m ping
ansible-playbook site.yml                       # or one at a time: playbooks/docker.yml, kubernetes.yml ...
```
`terraform destroy` removes everything; `terraform apply` rebuilds it identically (reproducible).

## Phase 7 - Monitoring
```bash
docker compose --profile monitoring up -d       # Prometheus :9090, Grafana :3000 (admin / $GRAFANA_PASSWORD), cAdvisor :8081
```
Grafana -> *TaskFlow Overview* is auto-provisioned. Generate load: `for i in $(seq 200); do curl -s localhost:5000/health >/dev/null; done`.

Kubernetes: `helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/k8s/kube-prometheus-stack-values.yaml && kubectl apply -f monitoring/k8s/servicemonitor.yaml`
then load the dashboard: `kubectl -n monitoring create configmap taskflow-dashboard --from-file=monitoring/grafana/dashboards/taskflow-overview.json && kubectl -n monitoring label configmap taskflow-dashboard grafana_dashboard=1`.

## Phase 8 - Logging
```bash
docker compose -f docker-compose.yml -f docker-compose.logging.yml up -d --build   # Kibana http://localhost:5601 -> data view "taskflow-*"
kubectl apply -f logging/k8s/logging-stack.yaml                                    # Kubernetes: Kibana NodePort 30601
```
Sysctl needed for Elasticsearch on Linux hosts: `sudo sysctl -w vm.max_map_count=262144`.

## Phase 9 - Security
* SonarQube: http://localhost:9000 (admin/admin -> change) -> create project `taskflow`, token -> Jenkins credential.
* Secrets: `k8s/base/secret.yaml`, `.env` (git-ignored), Jenkins credentials store.
* Image: non-root user, multi-stage, slim base, Trivy gate in Jenkinsfile. Local check: `trivy image taskflow:local`.
* RBAC: `kubectl auth can-i delete pods --as-group=taskflow-developers --as=dev -n taskflow` -> `no`.

## Phase 10 - Blue-Green
```bash
IMAGE_REPO=docker.io/YOUR_DOCKERHUB_USER/taskflow ./scripts/blue_green_deploy.sh <new-tag>
kubectl -n taskflow get svc taskflow -o jsonpath='{.spec.selector}'    # shows the live colour
./scripts/blue_green_rollback.sh                                       # instant rollback
```

## Phase 11 - GitOps (ArgoCD)
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d
kubectl -n argocd port-forward svc/argocd-server 8443:443        # https://localhost:8443
kubectl apply -f gitops/argocd/application.yaml
```
Demo: change `replicas` in `k8s/base/deployment-blue.yaml`, push - ArgoCD applies it. `kubectl edit` something - ArgoCD reverts it (self-heal).
