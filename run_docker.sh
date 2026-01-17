#!/bin/bash

# Nome da imagem
IMAGE_NAME="shortcut-creator"

# Construir a imagem (se necessário)
echo "Construindo imagem Docker..."
docker build -t $IMAGE_NAME .

# Permitir que o Docker acesse o servidor X local (Display)
echo "Configurando permissões do X11..."
xhost +local:docker

# Rodar o container
# -e DISPLAY: Passa a variável de ambiente do display
# -v /tmp/.X11-unix: Monta o socket do X11 para comunicação gráfica
# -v $HOME/Desktop:/root/Desktop: Mapeia o Desktop do host para o Desktop do root no container
# --rm: Remove o container após fechar
echo "Iniciando aplicação..."
docker run --rm -it \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v $HOME/Desktop:/root/Desktop \
    $IMAGE_NAME

