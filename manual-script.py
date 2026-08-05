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
