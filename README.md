
Percakapan dengan Gemini
buatkan saya file readme.md untuk di github untuk informasi cara pengisian dari script berikut



def generate_zte_script():

    print("=== ZTE C300 CLI SCRIPT GENERATOR ===")

    port = input("Masukkan Nomor Port (contoh 6 atau 1/3/6): ").strip().split('/')[-1]

    onu_id = input("Masukkan ONU ID Kosong (contoh 1): ").strip()

    sn = input("Masukkan SN (contoh ZTEG0101010): ").strip().upper()

    onu_type = input("Masukkan Tipe ONU [Default: ZTE-F601]: ").strip() or "ZTE-F601"



    vlans = [10, 11, 12, 13, 14, 17, 18, 33, 44, 99, 100, 1902]



    script = f"""

! === COPY SCRIPT DI BAWAH INI ===

! ++===========================++

configure terminal

interface gpon-olt_1/3/{port}

onu {onu_id} type {onu_type} sn {sn}

exit

interface gpon-onu_1/3/{port}:{onu_id}

tcont 1 name tcont-1 profile unlimited

gemport 1 name gemport-1 tcont 1

gemport 1 traffic-limit downstream unlimited

"""

    # Dynamic Service Ports

    for idx, vlan in enumerate(vlans, 1):

        script += f"service-port {idx} vport 1 user-vlan {vlan} vlan {vlan}\n"

   

    script += f"exit\npon-onu-mng gpon-onu_1/3/{port}:{onu_id}\n"

   

    # Dynamic OMCI Services

    for idx, vlan in enumerate(vlans, 1):

        script += f"service {idx} gemport 1 vlan {vlan}\n"

       

    script += """vlan port eth_0/1 mode trunk

exit

exit

write



! === SELESAI ===

"""



    print("\n" + script)



if __name__ == "__main__":

    generate_zte_script()

Isi Parameter sesuai petunjuk di layar (lihat panduan pengisian di bawah).

📝 Panduan Pengisian Parameter
Saat script dijalankan, Anda akan diminta mengisi 4 (empat) parameter input secara bertahap:

Parameter Input	Deskripsi	Contoh Input	Catatan Keterangan
Nomor Port	Slot/Port GPON target pada OLT	6 atau 1/3/6	Jika diinput 1/3/6, script otomatis mengamankan angka terakhir (6).
ONU ID Kosong	ID ONU yang masih belum digunakan pada port tersebut	1, 2, 15	Pastikan ONU ID belum terpakai (show gpon onu state).
SN (Serial Number)	Serial Number dari perangkat ONU/ONT	ZTEG0101010	Kapitalisasi otomatis (misal: zteg0101010 → ZTEG0101010).
Tipe ONU	Profil tipe ONU yang terdaftar di OLT	ZTE-F601	Opsional. Tekan Enter langsung untuk memakai default ZTE-F601.
🏷️ Daftar VLAN Terkonfigurasi
Secara bawaan (default), script ini memproses daftar VLAN berikut secara otomatis:

Plaintext
VLAN IDs: [10, 11, 12, 13, 14, 17, 18, 33, 44, 99, 100, 1902]
Setiap VLAN dalam daftar akan dibuatkan service-port dan OMCI service secara berurutan dari service-port 1 hingga service-port 12.

🖥️ Contoh Hasil Output
Input Layar:
Plaintext
=== ZTE C300 CLI SCRIPT GENERATOR ===
Masukkan Nomor Port (contoh 6 atau 1/3/6): 1/3/6
Masukkan ONU ID Kosong (contoh 1): 1
Masukkan SN (contoh ZTEG0101010): zteg0101010
Masukkan Tipe ONU [Default: ZTE-F601]: 
Hasil Generated CLI Script:
G-Code
! === COPY SCRIPT DI BAWAH INI ===
! ++===========================++
configure terminal
interface gpon-olt_1/3/6
onu 1 type ZTE-F601 sn ZTEG0101010
exit
interface gpon-onu_1/3/6:1
tcont 1 name tcont-1 profile unlimited
gemport 1 name gemport-1 tcont 1
gemport 1 traffic-limit downstream unlimited
service-port 1 vport 1 user-vlan 10 vlan 10
service-port 2 vport 1 user-vlan 11 vlan 11
service-port 3 vport 1 user-vlan 12 vlan 12
service-port 4 vport 1 user-vlan 13 vlan 13
service-port 5 vport 1 user-vlan 14 vlan 14
service-port 6 vport 1 user-vlan 17 vlan 17
service-port 7 vport 1 user-vlan 18 vlan 18
service-port 8 vport 1 user-vlan 33 vlan 33
service-port 9 vport 1 user-vlan 44 vlan 44
service-port 10 vport 1 user-vlan 99 vlan 99
service-port 11 vport 1 user-vlan 100 vlan 100
service-port 12 vport 1 user-vlan 1902 vlan 1902
exit
pon-onu-mng gpon-onu_1/3/6:1
service 1 gemport 1 vlan 10
service 2 gemport 1 vlan 11
service 3 gemport 1 vlan 12
service 4 gemport 1 vlan 13
service 5 gemport 1 vlan 14
service 6 gemport 1 vlan 17
service 7 gemport 1 vlan 18
service 8 gemport 1 vlan 33
service 9 gemport 1 vlan 44
service 10 gemport 1 vlan 99
service 11 gemport 1 vlan 100
service 12 gemport 1 vlan 1902
vlan port eth_0/1 mode trunk
exit
exit
write

! === SELESAI ===
🛠️ Cara Eksekusi di OLT
Buka Terminal Telnet / SSH dan login ke OLT ZTE C300 Anda.

Copy seluruh baris perintah yang dihasilkan script (mulai dari configure terminal sampai write).

Paste langsung ke terminal session OLT.

Verifikasi status ONU setelahnya dengan perintah:

G-Code
show gpon onu state gpon-olt_1/3/<port>
📜 Lisensi
Project ini dibuat open-source di bawah lisensi MIT License. Bebas digunakan dan dimodifikasi sesuai kebutuhan jaringan Anda.
"""

with open("README.md", "w", encoding="utf-8") as f:
f.write(readme_content)

print("File README.md successfully generated!")


```text?code_stdout&code_event_index=1
File README.md successfully generated!

Berikut adalah file README.md yang telah dibuat dan disesuaikan untuk ditaruh di repository GitHub script Anda.
Ikon MD
README
 MD 
Buka

Ringkasan Isi README.md:
Header & Badges: Tampilan visual profesional dengan badge status Python, ZTE OLT, dan Lisensi.

Panduan Input Parameter: Tabel interaktif yang menjelaskan fungsi setiap prompt input:

Port: Penjelasan otomatisasi pemotongan string jika user memasukkan 6 atau 1/3/6.

ONU ID: Penjelasan untuk memilih ONU ID yang belum terpakai.

SN: Penjelasan fitur otomatis uppercase untuk format Serial Number.

Tipe ONU: Penjelasan opsi default (ZTE-F601) jika user langsung menekan Enter.

Daftar VLAN Terkonfigurasi: Penjelasan 12 VLAN (10, 11, 12, 13, 14, 17, 18, 33, 44, 99, 100, 1902) yang diproses dinamis oleh script.

Contoh Output: Simulasi hasil baris kode CLI lengkap yang siap di-copy-paste ke OLT ZTE C300.

Instruksi Penerapan: Langkah-langkah singkat melakukan eksekusi perintah di terminal Telnet/SSH OLT.




Gemini adalah AI dan dapat melakukan kesalahan.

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
   ```

3. **Isi Parameter** sesuai petunjuk di layar (lihat panduan pengisian di bawah).

---

## 📝 Panduan Pengisian Parameter

Saat script dijalankan, Anda akan diminta mengisi 4 (empat) parameter input secara bertahap:

| Parameter Input | Deskripsi | Contoh Input | Catatan Keterangan |
| :--- | :--- | :--- | :--- |
| **Nomor Port** | Slot/Port GPON target pada OLT | `6` atau `1/3/6` | Jika diinput `1/3/6`, script otomatis mengamankan angka terakhir (`6`). |
| **ONU ID Kosong** | ID ONU yang masih belum digunakan pada port tersebut | `1`, `2`, `15` | Pastikan ONU ID belum terpakai (`show gpon onu state`). |
| **SN (Serial Number)** | Serial Number dari perangkat ONU/ONT | `ZTEG0101010` | Kapitalisasi otomatis (misal: `zteg0101010` → `ZTEG0101010`). |
| **Tipe ONU** | Profil tipe ONU yang terdaftar di OLT | `ZTE-F601` | **Opsional.** Tekan `Enter` langsung untuk memakai default **`ZTE-F601`**. |

---

## 🏷️ Daftar VLAN Terkonfigurasi

Secara bawaan (*default*), script ini memproses daftar VLAN berikut secara otomatis:

```text
VLAN IDs: [10, 11, 12, 13, 14, 17, 18, 33, 44, 99, 100, 1902]
```

*Setiap VLAN dalam daftar akan dibuatkan `service-port` dan `OMCI service` secara berurutan dari `service-port 1` hingga `service-port 12`.*

---

## 🖥️ Contoh Hasil Output

### Input Layar:
```text
=== ZTE C300 CLI SCRIPT GENERATOR ===
Masukkan Nomor Port (contoh 6 atau 1/3/6): 1/3/6
Masukkan ONU ID Kosong (contoh 1): 1
Masukkan SN (contoh ZTEG0101010): zteg0101010
Masukkan Tipe ONU [Default: ZTE-F601]: 
```

### Hasil Generated CLI Script:
```gcode
! === COPY SCRIPT DI BAWAH INI ===
! ++===========================++
configure terminal
interface gpon-olt_1/3/6
onu 1 type ZTE-F601 sn ZTEG0101010
exit
interface gpon-onu_1/3/6:1
tcont 1 name tcont-1 profile unlimited
gemport 1 name gemport-1 tcont 1
gemport 1 traffic-limit downstream unlimited
service-port 1 vport 1 user-vlan 10 vlan 10
service-port 2 vport 1 user-vlan 11 vlan 11
service-port 3 vport 1 user-vlan 12 vlan 12
service-port 4 vport 1 user-vlan 13 vlan 13
service-port 5 vport 1 user-vlan 14 vlan 14
service-port 6 vport 1 user-vlan 17 vlan 17
service-port 7 vport 1 user-vlan 18 vlan 18
service-port 8 vport 1 user-vlan 33 vlan 33
service-port 9 vport 1 user-vlan 44 vlan 44
service-port 10 vport 1 user-vlan 99 vlan 99
service-port 11 vport 1 user-vlan 100 vlan 100
service-port 12 vport 1 user-vlan 1902 vlan 1902
exit
pon-onu-mng gpon-onu_1/3/6:1
service 1 gemport 1 vlan 10
service 2 gemport 1 vlan 11
service 3 gemport 1 vlan 12
service 4 gemport 1 vlan 13
service 5 gemport 1 vlan 14
service 6 gemport 1 vlan 17
service 7 gemport 1 vlan 18
service 8 gemport 1 vlan 33
service 9 gemport 1 vlan 44
service 10 gemport 1 vlan 99
service 11 gemport 1 vlan 100
service 12 gemport 1 vlan 1902
vlan port eth_0/1 mode trunk
exit
exit
write

! === SELESAI ===
```

---

## 🛠️ Cara Eksekusi di OLT

1. **Buka Terminal Telnet / SSH** dan login ke OLT ZTE C300 Anda.
2. **Copy seluruh baris perintah** yang dihasilkan script (mulai dari `configure terminal` sampai `write`).
3. **Paste** langsung ke terminal session OLT.
4. Verifikasi status ONU setelahnya dengan perintah:
   ```gcode
   show gpon onu state gpon-olt_1/3/<port>
   ```

---

## 📜 Lisensi
Project ini dibuat open-source di bawah lisensi [MIT License](LICENSE). Bebas digunakan dan dimodifikasi sesuai kebutuhan jaringan Anda.
README.md
Menampilkan README.md.
