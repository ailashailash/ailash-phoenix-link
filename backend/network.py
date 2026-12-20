import socket, subprocess

def lan_ip():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try:
        s.connect(('192.0.2.1',80)); return s.getsockname()[0]
    except OSError: return '127.0.0.1'
    finally: s.close()

def interfaces():
    try:
        out=subprocess.run(['ip','-brief','addr'],capture_output=True,text=True,timeout=2)
        return out.stdout.strip().splitlines()
    except Exception: return []
