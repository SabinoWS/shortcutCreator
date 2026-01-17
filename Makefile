# Makefile para Shortcut Creator - Ubuntu 24
# Facilita a execução e manutenção do projeto

.PHONY: help run install install-tkinter check-deps clean test check format docker-build docker-run

# Variáveis
PYTHON := python3
APP := main.py
VENV := venv
PYTHON_VENV := $(VENV)/bin/python3
DOCKER_IMAGE := shortcut-creator

# Cores para output
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Comando padrão
.DEFAULT_GOAL := help

help: ## Mostra esta mensagem de ajuda
	@echo "$(GREEN)Shortcut Creator - Comandos disponíveis:$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

run: check-deps ## Executa o aplicativo localmente
	@echo "$(GREEN)Iniciando Shortcut Creator...$(NC)"
	$(PYTHON) $(APP)

# --- Comandos Docker ---

docker-build: ## Constrói a imagem Docker
	@echo "$(GREEN)Construindo imagem Docker...$(NC)"
	docker build -t $(DOCKER_IMAGE) .

docker-run: docker-build ## Executa a aplicação via Docker (com GUI)
	@echo "$(GREEN)Configurando permissões do X11...$(NC)"
	xhost +local:docker
	@echo "$(GREEN)Iniciando container...$(NC)"
	docker run --rm -it \
		--user $$(id -u):$$(id -g) \
		-e DISPLAY=$(DISPLAY) \
		-e HOME=/tmp \
		-v /tmp/.X11-unix:/tmp/.X11-unix \
		-v $(HOME)/Desktop:/tmp/Desktop \
		-v /usr/share/applications:/usr/share/applications:ro \
		-v /usr/share/icons:/usr/share/icons:ro \
		$(DOCKER_IMAGE)

build-linux: ## Cria um executável Linux (AppImage/Binary) usando Docker
	@echo "$(GREEN)Criando ambiente de build...$(NC)"
	@# Usamos a mesma imagem base ou uma python pura, mas precisamos instalar binutils e pyinstaller
	docker run --rm -v $$(pwd):/app -w /app python:3.11-slim /bin/bash -c "\
		apt-get update && \
		apt-get install -y python3-tk binutils && \
		pip install pyinstaller Pillow && \
		pyinstaller --onefile --name ShortcutCreator \
		--hidden-import=PIL \
		--hidden-import=PIL.ImageTk \
		--hidden-import=PIL._tkinter_finder \
		--hidden-import=tkinter \
		main.py && \
		chown -R $$(id -u):$$(id -g) dist/ build/ ShortcutCreator.spec \
	"
	@echo "$(GREEN)✓ Executável gerado na pasta dist/$(NC)"

# --- Comandos Utilitários Local ---

install: ## Verifica status das dependências (não falha se faltar algo)
	@echo "$(GREEN)Verificando dependências...$(NC)"
	@if $(PYTHON) --version >/dev/null 2>&1; then \
		echo "$(GREEN)✓ Python encontrado: $$($(PYTHON) --version 2>&1)$(NC)"; \
	else \
		echo "$(RED)✗ Python 3 não encontrado!$(NC)"; \
	fi
	@if $(PYTHON) -c "import tkinter" 2>/dev/null; then \
		echo "$(GREEN)✓ tkinter está instalado$(NC)"; \
	else \
		echo "$(RED)✗ tkinter não encontrado!$(NC)"; \
		echo "$(YELLOW)  Execute: make install-tkinter$(NC)"; \
	fi

check-deps: ## Verifica dependências e falha se algo estiver faltando
	@echo "$(GREEN)Verificando dependências...$(NC)"
	@$(PYTHON) --version || (echo "$(RED)✗ Python 3 não encontrado!$(NC)" && exit 1)
	@echo "$(GREEN)✓ Python encontrado$(NC)"
	@$(PYTHON) -c "import tkinter" 2>/dev/null && echo "$(GREEN)✓ tkinter está instalado$(NC)" || (echo "$(RED)✗ tkinter não encontrado!$(NC)" && echo "$(YELLOW)Execute: make install-tkinter$(NC)" && exit 1)

install-tkinter: ## Instala tkinter no Ubuntu/Debian
	@echo "$(GREEN)Instalando python3-tk...$(NC)"
	@echo "$(YELLOW)Será necessário inserir sua senha de administrador$(NC)"
	sudo apt-get update && sudo apt-get install -y python3-tk
	@echo "$(GREEN)✓ tkinter instalado com sucesso!$(NC)"

install-venv: ## Cria ambiente virtual (opcional)
	@echo "$(GREEN)Criando ambiente virtual...$(NC)"
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)✓ Ambiente virtual criado em $(VENV)$(NC)"
	@echo "$(YELLOW)Para ativar: source $(VENV)/bin/activate$(NC)"

run-venv: install-venv ## Executa usando ambiente virtual
	@echo "$(GREEN)Executando com ambiente virtual...$(NC)"
	$(PYTHON_VENV) $(APP)

check: ## Verifica sintaxe dos arquivos Python
	@echo "$(GREEN)Verificando sintaxe Python...$(NC)"
	@$(PYTHON) -m py_compile $(APP) core/*.py gui/*.py 2>&1 || (echo "$(RED)Erros encontrados!$(NC)" && exit 1)
	@echo "$(GREEN)✓ Sintaxe OK$(NC)"

test: ## Testa funcionalidades básicas (se implementado)
	@echo "$(GREEN)Executando testes...$(NC)"
	@$(PYTHON) -c "from core.desktop_manager import DesktopManager; dm = DesktopManager(); print(f'Desktop: {dm.get_desktop_path()}'); print(f'Shortcuts: {len(dm.list_shortcuts())}')" || (echo "$(RED)Teste falhou!$(NC)" && exit 1)
	@echo "$(GREEN)✓ Testes básicos OK$(NC)"

clean: ## Remove arquivos temporários e cache Python
	@echo "$(GREEN)Limpando arquivos temporários...$(NC)"
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type f -name ".DS_Store" -delete 2>/dev/null || true
	@echo "$(GREEN)✓ Limpeza concluída$(NC)"

clean-venv: ## Remove ambiente virtual
	@echo "$(GREEN)Removendo ambiente virtual...$(NC)"
	rm -rf $(VENV)
	@echo "$(GREEN)✓ Ambiente virtual removido$(NC)"

info: ## Mostra informações do sistema e projeto
	@echo "$(GREEN)=== Informações do Sistema ===$(NC)"
	@echo "Python: $$($(PYTHON) --version 2>&1)"
	@echo "Diretório: $$(pwd)"
	@echo ""
	@echo "$(GREEN)=== Verificando tkinter ===$(NC)"
	@$(PYTHON) -c "import tkinter; print('✓ tkinter disponível')" 2>/dev/null || echo "$(RED)✗ tkinter não encontrado$(NC)"
	@echo ""
	@echo "$(GREEN)=== Estrutura do Projeto ===$(NC)"
	@find . -type f -name "*.py" ! -path "./$(VENV)/*" ! -path "./.git/*" | sort

dev: check run ## Verifica sintaxe e executa (desenvolvimento)

setup: install-tkinter check-deps ## Instala todas as dependências necessárias

all: check-deps check test ## Verifica dependências, sintaxe e testa tudo
