"""Diagnosa koneksi SSH ke OLT ZTE C300.

Jalankan: python debug_ssh.py
Script ini mencoba beberapa metode koneksi dan menampilkan detail kegagalan
untuk menemukan penyebab error "No existing session".
"""
import json
import logging
import sys
import traceback

import paramiko

CONFIG = 'config.json'


def load():
    with open(CONFIG, 'r', encoding='utf-8') as f:
        return json.load(f)['olt']


def try_connect(name, cfg, timeout=30, pty=True, algo_note=''):
    logging.info('=' * 70)
    logging.info(f'PERCOBAAN: {name}{algo_note}')
    logging.info('=' * 70)
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            hostname=cfg['host'],
            port=int(cfg.get('port', 22)),
            username=cfg['username'],
            password=cfg['password'],
            timeout=timeout,
            banner_timeout=timeout,
            auth_timeout=timeout,
            look_for_keys=False,
            allow_agent=False,
            disabled_algorithms={
                'kex': ['diffie-hellman-group16-sha512'],
            },
        )
        t = client.get_transport()
        sec = t.get_security_options()
        print(f'[{name}] SSH terkoneksi. Negosiasi algoritma:')
        print(f'  kex     : {sec.kex}')
        print(f'  cipher  : {sec.ciphers}')
        print(f'  mac     : {sec.digests}')
        print(f'  hostkey : {sec.key_types}')
        chan = None
        if pty:
            chan = client.invoke_shell(term='vt100', width=250, height=500)
        else:
            chan = client.get_transport().open_session()
            chan.invoke_shell()
        import time
        time.sleep(2)
        data = b''
        while chan.recv_ready():
            data += chan.recv(65535)
        print(f'[{name}] Prompt/login awal yang diterima:')
        print(data.decode('utf-8', errors='replace') or '(kosong)')
        print(f'[{name}] SUKSES')
        return True
    except Exception as e:
        print(f'[{name}] GAGAL: {type(e).__name__}: {e}')
        return False
    finally:
        try:
            client.close()
        except Exception:
            pass


def main():
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s %(levelname)s %(name)s: %(message)s',
        stream=sys.stdout,
    )
    cfg = load()
    print(f'Mencoba koneksi ke {cfg["host"]}:{cfg.get("port", 22)} user={cfg["username"]}')
    ok = False
    for attempt in range(1, 4):
        print(f'\n--- Percobaan ke-{attempt} ---')
        if try_connect(f'attempt-{attempt}-pty', cfg, timeout=30, pty=True):
            ok = True
            break
        if try_connect(f'attempt-{attempt}-no-pty', cfg, timeout=30, pty=False):
            ok = True
            break
    if not ok:
        print()
        print('Semua percobaan gagal. Periksa:')
        print('1. Apakah bisa konek manual via PuTTY/terminal dengan user yang sama?')
        print('2. Apakah ada session SSH lain yang menggantung di OLT (limit session)?')
        print('   -> cek via telnet/console: show sshd-session atau restart sshd')
        print('3. Apakah port SSH benar (22) dan OLT bisa di-ping?')
        print('4. Salin output DEBUG di atas ke developer untuk analisa lebih lanjut.')
        sys.exit(1)
    print('\nKoneksi SSH berhasil ditemukan.')


if __name__ == '__main__':
    main()
