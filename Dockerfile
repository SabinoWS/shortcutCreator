FROM python:3.11-slim

# Variáveis de ambiente para Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    python3-tk \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Instalar Pillow via pip (garante instalação no Python correto /usr/local)
RUN pip install Pillow

WORKDIR /app

# Copiar os arquivos do projeto
COPY . .

# Comando padrão ao iniciar o container
CMD ["python", "main.py"]
