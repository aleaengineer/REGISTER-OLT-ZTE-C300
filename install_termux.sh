#!/data/data/com.termux/files/usr/bin/bash
# Install environment untuk REGISTER-ONU di Termux
# Jalankan: bash install_termux.sh

echo "[1/4] Update package Termux..."
pkg update -y && pkg upgrade -y

echo "[2/4] Install Python + cryptography (dependensi paramiko)..."
pkg install -y python python-cryptography

echo "[3/4] Install paramiko via pip..."
pip install paramiko

echo "[4/4] Verifikasi..."
python -c "import paramiko; print('paramiko', paramiko.__version__, 'OK')"

echo ""
echo "Selesai. Cara pakai:"
echo "  cp config.json config.json.bak"
echo "  nano config.json    (isi IP/user/password OLT)"
echo "  python register_onu.py            (jalankan register)"
echo "  python register_onu.py --dry-run  (preview tanpa eksekusi)"
