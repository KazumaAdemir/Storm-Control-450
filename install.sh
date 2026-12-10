#!/bin/bash
set -e
echo "=== Storm Control 450 — Instalação ==="

echo "[1/4] Dependências GTK4..."
sudo dnf install -y python3-gobject gtk4 libadwaita

echo "[2/4] acpi_call..."
sudo dnf copr enable -y rhea/acpi_call
sudo dnf install -y dkms "kernel-devel-$(uname -r)" acpi_call-dkms
sudo dkms install -m acpi_call -v 1.2.2 -k "$(uname -r)" --force

echo "[3/4] Carregando módulo..."
sudo modprobe acpi_call || echo "AVISO: Secure Boot pode estar ativo."

echo "[4/4] Permissões..."
chmod +x storm_helper.sh storm_control.py

echo ""
echo "=== Pronto! Execute: ./storm_control.py ==="
