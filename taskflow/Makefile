.PHONY: test run up down monitoring logging k8s-apply k8s-delete lint
test:        ; cd app && pip install -q -r requirements-dev.txt && pytest --cov=taskflow
up:          ; docker compose up -d --build
down:        ; docker compose down
monitoring:  ; docker compose --profile monitoring up -d
logging:     ; docker compose -f docker-compose.yml -f docker-compose.logging.yml up -d --build
k8s-apply:   ; kubectl apply -k k8s/base
k8s-delete:  ; kubectl delete -k k8s/base
lint:        ; kubectl kustomize k8s/base >/dev/null && terraform -chdir=terraform fmt -check -recursive && ansible-playbook --syntax-check -i ansible/inventory/hosts.ini.example ansible/site.yml
