import sys
import threading
import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyUSB0"
BAUD = int(sys.argv[2]) if len(sys.argv) > 2 else 115200


def reader(ser: serial.Serial) -> None:
    try:
        while ser.is_open:
            data = ser.read(ser.in_waiting or 1)
            if data:
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
    except serial.SerialException:
        pass


def main() -> None:
    with serial.Serial(PORT, BAUD, timeout=0.1) as ser:
        print(f"Conectado em {PORT} @ {BAUD}. Use Ctrl+C para sair.")
        t = threading.Thread(target=reader, args=(ser,), daemon=True)
        t.start()

        try:
            while True:
                line = sys.stdin.readline()
                if not line:
                    break
                # NuttShell costuma esperar CR+LF ou LF; ajuste se precisar
                ser.write(line.replace("\n", "\r\n").encode("utf-8"))
        except KeyboardInterrupt:
            print("\nSaindo...")


if __name__ == "__main__":
    main()
