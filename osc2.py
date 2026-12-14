import serial
import threading
import time
# sudo usermod -aG dialout $USER (depois faça logout/login).
BAUD = 115200
PORTAS = ['/dev/ttyUSB0', '/dev/ttyUSB1', '/dev/ttyACM0']

ser = None

for porta in PORTAS:
    try:
        ser = serial.Serial(porta, BAUD, timeout=1, dsrdtr=False, rtscts=False)
        print(f"✅ Conectado em {porta}")
        time.sleep(2)  # dá tempo pro ESP32 inicializar
        break
    except Exception as e:
        print(f"⚠️ Não consegui abrir {porta}: {e}")

if ser is None:
    print("❌ Nenhuma porta serial disponível.")
    exit(1)

rodando = True


def ler_serial():
    """Thread que lê continuamente da serial e imprime."""
    while rodando:
        try:
            linha = ser.readline().decode(errors='ignore').strip()
            if linha:
                print(f"< {linha}")
        except serial.SerialException as e:
            print(f"❌ Erro na leitura: {e}")
            break


def enviar(comando: str):
    """Envia um comando terminado em \\n para o ESP32."""
    ser.write((comando + "\n").encode())
    ser.flush()


thread_leitura = threading.Thread(target=ler_serial, daemon=True)
thread_leitura.start()

print("Digite comandos para enviar (Ctrl+C ou 'sair' para encerrar).")

try:
    while True:
        cmd = input()
        if cmd.strip().lower() in ("sair", "exit", "quit"):
            break
        if cmd:
            enviar(cmd)
            print(f"> {cmd}")
except KeyboardInterrupt:
    pass
finally:
    rodando = False
    thread_leitura.join(timeout=2)
    ser.close()
    print("\n🔌 Porta serial fechada.")
