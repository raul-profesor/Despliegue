.PHONY: all infra config deploy destroy validate clean

TERRAFORM_DIR := terraform
ANSIBLE_DIR   := ansible
INVENTORY     := inventory/hosts.ini

TF_ARGS ?=
ANSIBLE_ARGS ?=

all: deploy

infra:
	@echo "==> Inicializando y aplicando Terraform..."
	cd $(TERRAFORM_DIR) && terraform init
	cd $(TERRAFORM_DIR) && terraform apply -auto-approve $(TF_ARGS)

config:
	@echo "==> Configurando la instancia con Ansible..."
	cd $(ANSIBLE_DIR) && ansible-playbook -i $(INVENTORY) playbook.yml $(ANSIBLE_ARGS)

deploy: infra config

destroy:
	@echo "==> Destruyendo infraestructura..."
	cd $(TERRAFORM_DIR) && terraform destroy -auto-approve $(TF_ARGS)

validate:
	@echo "==> Validando Terraform..."
	cd $(TERRAFORM_DIR) && terraform init -backend=false
	cd $(TERRAFORM_DIR) && terraform validate
	@echo "==> Validando Ansible..."
	@echo -e "[flask]\n1.2.3.4" > /tmp/ansible-inventory-test-debug.ini
	cd $(ANSIBLE_DIR) && ansible-playbook --syntax-check -i /tmp/ansible-inventory-test-debug.ini playbook.yml

clean:
	@echo "==> Limpiando archivos temporales de Terraform..."
	rm -rf $(TERRAFORM_DIR)/.terraform
	rm -f $(TERRAFORM_DIR)/*.tfstate $(TERRAFORM_DIR)/*.tfstate.*
