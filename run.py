"""Inicia la app de la Feria de San Isidro en http://localhost:5000"""
import os
import socket
import sys
import threading
import webbrowser

from waitress import serve

from feria import create_app

PUERTO = int(os.environ.get("PUERTO", "5000"))


def ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    app = create_app()
    print("=" * 60)
    print("  Feria de San Isidro - servidor encendido")
    print(f"  En este portátil:      http://localhost:{PUERTO}")
    print(f"  En la misma red WiFi:  http://{ip_local()}:{PUERTO}")
    print(f"  Base de datos:         {app.config['DATABASE']}")
    print("  Para apagar: cierra esta ventana o presiona Ctrl+C")
    print("=" * 60)
    if "--sin-navegador" not in sys.argv:
        threading.Timer(1.5, webbrowser.open, [f"http://localhost:{PUERTO}"]).start()
    serve(app, host="0.0.0.0", port=PUERTO, threads=8)
