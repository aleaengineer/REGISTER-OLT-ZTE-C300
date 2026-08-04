# ZTE C300 OLT CLI Script Generator 🚀

[![Python Version](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![Device Support](https://img.shields.io/badge/OLT-ZTE--C300-orange.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

Script Python sederhana untuk men-generate perintah Command Line Interface (CLI) OLT ZTE C300 secara otomatis saat melakukan registrasi/konfigurasi ONU baru. 

Script ini secara otomatis mengonfigurasi **TCONT**, **GEMPORT**, **Dynamic Service Ports**, dan **OMCI Services** untuk daftar VLAN yang telah ditentukan secara terpusat.

---

## 📋 Daftar Isi
- [Fitur Utama](#-fitur-utama)
- [Prasyarat](#-prasyarat)
- [Cara Penggunaan](#-cara-penggunaan)
- [Panduan Pengisian Parameter](#-panduan-pengisian-parameter)
- [Daftar VLAN Terkonfigurasi](#-daftar-vlan-terkonfigurasi)
- [Contoh Hasil Output](#-contoh-hasil-output)
- [Cara Eksekusi di OLT](#-cara-eksekusi-di-olt)

---

## ✨ Fitur Utama
- ⚡ **Auto Parsing Port**: Menerima input nomor port tunggal (misal `6`) maupun format path lengkap (misal `1/3/6`).
- 🔤 **Auto Uppercase SN**: Serial Number otomatis diubah ke huruf kapital untuk mencegah kesalahan sintaks CLI.
- 🎯 **Default ONU Type**: Menggunakan tipe default `ZTE-F601` jika opsi dikosongkan (cukup tekan `Enter`).
- 🌐 **Dynamic VLAN Provisioning**: Mengonfigurasi 12 VLAN secara otomatis tanpa perlu penulisan manual satu per satu.
- 💾 **Auto Save Config**: Sudah menyertakan perintah `write` di akhir script untuk menyimpan konfigurasi OLT.

---

## 💻 Prasyarat
Sebelum menjalankan script ini, pastikan sistem Anda telah terinstall:
- **Python 3.x** (Tidak memerlukan library tambahan / standard built-in Python).

---

## 🚀 Cara Penggunaan

1. **Clone atau Simpan Script**
   Simpan kode script ke dalam file dengan nama `zte_generator.py`.

2. **Jalankan melalui Terminal / Command Prompt**
   ```bash
   python zte_generator.py
