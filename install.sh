#!/bin/bash

# Renkler
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

clear
echo -e "${GREEN}╔════════════════════════════════════════╗"
echo -e "║   TERMUX MEDIA DOWNLOADER KURULUMU    ║"
echo -e "╚════════════════════════════════════════╝${NC}"
echo ""

# Güncelleme
echo -e "${YELLOW}[*] Sistem güncelleniyor...${NC}"
pkg update -y && pkg upgrade -y

# Paketler
echo -e "${YELLOW}[*] Gerekli paketler kuruluyor...${NC}"
pkg install -y python python-pip ffmpeg git

# Python paketleri
echo -e "${YELLOW}[*] Python kütüphaneleri kuruluyor...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# Storage izni
echo -e "${YELLOW}[*] Storage izni alınıyor...${NC}"
termux-setup-storage

# Kısayol oluştur
echo -e "${YELLOW}[*] Kısayol oluşturuluyor...${NC}"
echo "python $(pwd)/main.py" > $PREFIX/bin/tmd
chmod +x $PREFIX/bin/tmd

echo -e "${GREEN}[✓] Kurulum tamamlandı!"
echo -e "${GREEN}Başlatmak için: tmd${NC}"
