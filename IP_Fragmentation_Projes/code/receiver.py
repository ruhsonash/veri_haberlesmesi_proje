import socket

PORT = 5005
IDLE_TIMEOUT = 2.0   # son paketten sonra 2 sn sessizlik olursa dinlemeyi bitir

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 * 1024 * 1024)
s.bind(("127.0.0.1", PORT))
s.settimeout(30)     # ilk paketi en fazla 30 sn bekle

count = 0
try:
    while True:
        data, addr = s.recvfrom(65535)
        count += 1
        s.settimeout(IDLE_TIMEOUT)
except socket.timeout:
    pass

print(f"RECEIVED={count}")
