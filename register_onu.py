"""Auto-register ONU uncfg pada OLT ZTE C300 via SSH.

Penggunaan:
    python register_onu.py              # scan + konfirmasi + eksekusi
    python register_onu.py --dry-run    # preview tanpa mengubah konfigurasi
    python register_onu.py --config config.json
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime

import paramiko

PROMPT_RE = re.compile(r'^.*[#>]\s*$')
PASSWORD_RE = re.compile(r'(?i)password\s*:\s*$')
CONFIRM_RE = re.compile(r'(?i)(y/n|yes/no)')
ONU_UNCfg_RE = re.compile(r'gpon-onu_1/3/(\d+):\d+\s+(\S+)')
ONU_STATE_RE = re.compile(r'^\s*1/3/(\d+):(\d+)\s', re.MULTILINE)
ONU_NUMBER_RE = re.compile(r'ONU Number:\s*(\d+)/(\d+)')
ERROR_RE = re.compile(r'(?i)error|fail|invalid|repeat|exist|already|denied')


def log_result(log_file, message):
    line = f'[{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}] {message}'
    print(line)
    if log_file:
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
        except OSError:
            pass


class OLTClient:
    def __init__(self, cfg):
        self.cfg = cfg['olt']
        self.client = None
        self.channel = None
        self.enable_password = str(self.cfg.get('enable_password', '') or '')
        self.disabled_algorithms = {
            'kex': ['diffie-hellman-group16-sha512'],
        }
        user_disabled = self.cfg.get('ssh_disabled_algorithms', {})
        for key, values in user_disabled.items():
            self.disabled_algorithms.setdefault(key, [])
            self.disabled_algorithms[key] = list(
                dict.fromkeys(self.disabled_algorithms[key] + list(values))
            )

    def connect(self, retries=3):
        last_err = None
        for attempt in range(1, retries + 1):
            try:
                self.client = paramiko.SSHClient()
                self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                self.client.connect(
                    hostname=self.cfg['host'],
                    port=int(self.cfg.get('port', 22)),
                    username=self.cfg['username'],
                    password=self.cfg['password'],
                    timeout=30,
                    banner_timeout=30,
                    auth_timeout=30,
                    look_for_keys=False,
                    allow_agent=False,
                    disabled_algorithms=self.disabled_algorithms,
                )
                self.channel = self.client.invoke_shell(width=250, height=500)
                self.channel.settimeout(5)
                first = self._read_until_prompt()
                last = first.strip().splitlines()[-1] if first.strip() else ''
                if last.endswith('>'):
                    self._send_raw('enable')
                    self._read_until_prompt()
                self._send_raw('terminal length 0')
                self._read_until_prompt()
                return
            except Exception as e:
                last_err = e
                self.close()
                if attempt < retries:
                    time.sleep(2)
        raise last_err

    def send(self, command, timeout=20):
        self._send_raw(command)
        return self._read_until_prompt(timeout)

    def _send_raw(self, command):
        self.channel.send(str(command) + '\r')

    def _read_until_prompt(self, timeout=20):
        lines = []
        buf = b''
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.channel.recv_ready():
                buf += self.channel.recv(65535)
                while b'\n' in buf:
                    raw, buf = buf.split(b'\n', 1)
                    line = raw.decode('utf-8', errors='replace').rstrip('\r')
                    stripped = line.strip()
                    if re.search(r'(?i)--\s*more\s*--', stripped):
                        self._send_raw(' ')
                        continue
                    lines.append(line)
                    if PASSWORD_RE.search(stripped):
                        self._send_raw(self.enable_password)
                        continue
                    if CONFIRM_RE.search(stripped) and stripped.endswith((':', '?', ']')):
                        self._send_raw('y')
                        continue
                    if PROMPT_RE.match(stripped):
                        return '\n'.join(lines)
            else:
                time.sleep(0.05)
                leftover = buf.decode('utf-8', errors='replace').strip()
                if leftover and PROMPT_RE.match(leftover) and not self.channel.recv_ready():
                    lines.append(leftover)
                    return '\n'.join(lines)
        raise TimeoutError('Waktu tunggu prompt OLT habis')

    def close(self):
        try:
            if self.channel:
                self.channel.close()
        except Exception:
            pass
        try:
            if self.client:
                self.client.close()
        except Exception:
            pass


def parse_uncfg(text):
    result = {}
    for m in ONU_UNCfg_RE.finditer(text):
        result.setdefault(m.group(1), []).append(m.group(2))
    return result


def parse_onu_state(text):
    used = set()
    for m in ONU_STATE_RE.finditer(text):
        used.add(int(m.group(2)))
    total = None
    m = ONU_NUMBER_RE.search(text)
    if m:
        total = (int(m.group(1)), int(m.group(2)))
    return used, total


def find_free_id(used, start, end):
    for i in range(start, end + 1):
        if i not in used:
            return i
    return None


def build_commands(port, onu_id, sn, cfg):
    vlans = cfg['vlan_list']
    cmds = [
        'configure terminal',
        f'interface gpon-olt_1/3/{port}',
        f'onu {onu_id} type {cfg["onu_type"]} sn {sn}',
        'exit',
        f'show gpon onu state gpon-olt_1/3/{port}',
        f'interface gpon-onu_1/3/{port}:{onu_id}',
        f'tcont 1 name {cfg["tcont_name"]} profile {cfg["tcont_profile"]}',
        f'gemport 1 name {cfg["gemport_name"]} tcont 1',
        'gemport 1 traffic-limit downstream unlimited',
    ]
    for i, vlan in enumerate(vlans, 1):
        cmds.append(f'service-port {i} vport 1 user-vlan {vlan} vlan {vlan}')
    cmds.append('exit')
    cmds.append(f'pon-onu-mng gpon-onu_1/3/{port}:{onu_id}')
    for i, vlan in enumerate(vlans, 1):
        cmds.append(f'service {i} gemport 1 vlan {vlan}')
    cmds.append('vlan port eth_0/1 mode trunk')
    cmds.append('exit')
    cmds.append('exit')
    return cmds


def main():
    parser = argparse.ArgumentParser(description='Auto-register ONU uncfg pada OLT ZTE C300')
    parser.add_argument('--config', default='config.json', help='path ke config.json')
    parser.add_argument('--dry-run', action='store_true', help='preview perintah tanpa eksekusi')
    args = parser.parse_args()

    try:
        with open(args.config, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
    except FileNotFoundError:
        print(f'File config tidak ditemukan: {args.config}')
        sys.exit(1)

    log_file = cfg.get('log_file', 'register_log.txt')
    id_start, id_end = cfg.get('onu_id_range', [1, 128])

    olt = OLTClient(cfg)
    print(f'Menyambungkan ke {cfg["olt"]["host"]} ...')
    try:
        olt.connect()
    except Exception as e:
        print(f'Gagal koneksi ke OLT: {e}')
        print('Petunjuk: jalankan "python debug_ssh.py" untuk diagnosa detail,')
        print('atau cek apakah session SSH lain sedang menggantung di OLT.')
        sys.exit(1)

    try:
        out = olt.send('show gpon onu uncfg')
        uncfg = parse_uncfg(out)
        total_sn = sum(len(v) for v in uncfg.values())
        if not uncfg:
            print('Tidak ada ONU uncfg. Selesai.')
            return
        print(f'Ditemukan {total_sn} ONU uncfg pada {len(uncfg)} port.')

        plan = []
        for port in sorted(uncfg, key=int):
            out = olt.send(f'show gpon onu state gpon-olt_1/3/{port}')
            used, _total = parse_onu_state(out)
            for sn in uncfg[port]:
                free = find_free_id(used, id_start, id_end)
                if free is None:
                    log_result(log_file, f'GAGAL port {port} SN {sn}: semua ONU ID {id_start}-{id_end} terisi')
                    continue
                used.add(free)
                plan.append({'port': port, 'onu_id': free, 'sn': sn})

        print()
        print('Rencana registrasi:')
        print(f"{'Port':<6}{'ONU ID':<10}SN")
        print('-' * 40)
        for item in plan:
            print(f"{item['port']:<6}{item['onu_id']:<10}{item['sn']}")

        if args.dry_run:
            print()
            print('[MODE DRY-RUN] Perintah yang akan dikirim ke OLT:')
            for item in plan:
                print()
                print(f"--- Port {item['port']} | ONU ID {item['onu_id']} | SN {item['sn']} ---")
                for cmd in build_commands(item['port'], item['onu_id'], item['sn'], cfg):
                    print('  ' + cmd)
            return

        if not plan:
            print('Tidak ada ONU yang bisa diregister (semua ID terisi).')
            return

        answer = input(f'Register {len(plan)} ONU di atas? (Y/n): ').strip().lower()
        if answer not in ('y', 'yes', ''):
            print('Dibatalkan.')
            return

        for item in plan:
            port, onu_id, sn = item['port'], item['onu_id'], item['sn']
            label = f'port {port} | ID {onu_id} | SN {sn}'
            try:
                cmds = build_commands(port, onu_id, sn, cfg)
                status = 'SUKSES'
                for i, cmd in enumerate(cmds):
                    out = olt.send(cmd)
                    if i == 2 and ERROR_RE.search(out):
                        status = 'GAGAL (register ONU ditolak OLT)'
                        olt.send('exit')
                        olt.send('exit')
                        break
                    if i == 4 and not re.search(rf'1/3/{port}:{onu_id}\b', out):
                        status = 'GAGAL (ONU tidak muncul di show gpon onu state)'
                        olt.send('exit')
                        break
                log_result(log_file, f'{label} | {status}')
            except Exception as e:
                log_result(log_file, f'{label} | GAGAL ({e})')
                print('Menghentikan proses karena koneksi bermasalah.')
                break

        try:
            olt.send('write')
            log_result(log_file, 'Konfigurasi disimpan (write).')
        except Exception as e:
            log_result(log_file, f'GAGAL write ({e})')
    finally:
        olt.close()


if __name__ == '__main__':
    main()
