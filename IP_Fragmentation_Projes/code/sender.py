import socket, sys, time

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000     # kaç paket
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 4000  # her paketin veri boyutu

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for i in range(N):
    payload = i.to_bytes(4, "big") + bytes(SIZE - 4)    # ilk 4 byte = paket numarası
    s.sendto(payload, ("127.0.0.1", 5005))
    time.sleep(0.001)   # 1 ms bekle, alıcının tamponu taşmasın

print(f"SENT={N}")
