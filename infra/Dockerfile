FROM python:3.11-slim
LABEL authors="Aaron"

# Define o diretório de trabalho
WORKDIR /app

# Variáveis de ambiente para otimizar o Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala dependências básicas do sistema necessárias para rodar scripts de instalação
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    curl \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala as bibliotecas Python (incluindo o playwright lib)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ⚠️ AQUI ESTÁ O COMANDO MÁGICO
# 1. Instala APENAS o navegador Firefox (--with-deps instala as dependências de sistema do Linux necessárias para ele rodar)
RUN playwright install firefox --with-deps

# Copia o restante do código
COPY . .

# Cria a pasta de downloads
RUN mkdir -p storage

EXPOSE 8000

# Inicia a API
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]