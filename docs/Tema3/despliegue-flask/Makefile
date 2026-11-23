.PHONY: all deploy deploy-ok deploy-debug infra infra-ok infra-debug
.PHONY: config config-ok config-debug destroy destroy-all validate validate-all clean clean-all

TF_ARGS ?=
ANSIBLE_ARGS ?=

all: deploy

deploy-ok:
	$(MAKE) -C despliegue_OK deploy TF_ARGS="$(TF_ARGS)" ANSIBLE_ARGS="$(ANSIBLE_ARGS)"

deploy-debug:
	$(MAKE) -C despliegue_debug deploy TF_ARGS="$(TF_ARGS)" ANSIBLE_ARGS="$(ANSIBLE_ARGS)"

deploy: deploy-ok deploy-debug

infra-ok:
	$(MAKE) -C despliegue_OK infra TF_ARGS="$(TF_ARGS)"

infra-debug:
	$(MAKE) -C despliegue_debug infra TF_ARGS="$(TF_ARGS)"

infra: infra-ok infra-debug

config-ok:
	$(MAKE) -C despliegue_OK config ANSIBLE_ARGS="$(ANSIBLE_ARGS)"

config-debug:
	$(MAKE) -C despliegue_debug config ANSIBLE_ARGS="$(ANSIBLE_ARGS)"

config: config-ok config-debug

destroy-ok:
	$(MAKE) -C despliegue_OK destroy TF_ARGS="$(TF_ARGS)"

destroy-debug:
	$(MAKE) -C despliegue_debug destroy TF_ARGS="$(TF_ARGS)"

destroy-all: destroy-ok destroy-debug

validate-ok:
	$(MAKE) -C despliegue_OK validate

validate-debug:
	$(MAKE) -C despliegue_debug validate

validate-all: validate-ok validate-debug

clean-ok:
	$(MAKE) -C despliegue_OK clean

clean-debug:
	$(MAKE) -C despliegue_debug clean

clean-all: clean-ok clean-debug
