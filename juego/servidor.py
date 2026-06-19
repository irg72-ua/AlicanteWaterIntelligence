"""
Servidor AWI — Alicante Water Intelligence
==========================================
Ejecutar:   python servidor.py
Acceder:    http://TU_IP:8080  (o http://localhost:8080)

Cualquier persona en tu misma red WiFi puede jugar desde su móvil/PC.
Las respuestas se guardan automáticamente en 'respuestas_awi.xlsx'.
"""

import http.server
import json
import os
import sys
import csv
import datetime
import socket
import threading

PORT = 8080
EXCEL_FILE = 'respuestas_awi.xlsx'
CSV_FILE = 'respuestas_awi.csv'

# Columnas que queremos extraer del JSON de cada jugador
COLUMNS = [
    'timestamp', 'nombre', 'barrio', 'eco_score', 'perfil', 'puntos', 'racha_max',
    'litros_dia', 'ahorro_potencial_dia',
    # Variables inferidas del juego
    'n_hab', 'tipo', 'jardin', 'piscina',
    'ducha_dur', 'duchas_dia', 'noche_dur',
    'lav_freq', 'lav_carga',
    'lavav', 'fregar',
    'ac', 'tolerancia',
    'ocio', 'piscina_uso',
    'fuga_reac', 'mant',
    'factura_reac', 'fugas_aw',
    'grifo_dientes',
    'lavar_fruta', 'reutiliza',
    'plantas', 'riego',
    'mascotas',
    'deporte', 'ducha_dep', 'ropa_dep',
    'motiv', 'tech',
    'ritmo',
]


def flatten_data(data):
    """Flatten the nested JSON into a single row dict."""
    row = {}
    # Top-level fields
    for k in ['timestamp', 'nombre', 'barrio', 'eco_score', 'perfil', 'puntos',
              'racha_max', 'litros_dia', 'ahorro_potencial_dia']:
        row[k] = data.get(k, '')
    # Variables inferidas
    variables = data.get('variables', {})
    for k in COLUMNS:
        if k not in row:
            val = variables.get(k, '')
            if isinstance(val, bool):
                val = 'Sí' if val else 'No'
            row[k] = val
    # Respuestas individuales (como texto)
    respuestas = data.get('respuestas', [])
    for r in respuestas:
        row[f'pregunta_{r["id"]}'] = r.get('opcion', '')
        row[f'pts_{r["id"]}'] = r.get('pts', '')
    return row


def save_to_csv(data):
    """Append a row to the CSV file."""
    row = flatten_data(data)
    file_exists = os.path.exists(CSV_FILE)

    # Get all column names (base + dynamic question columns)
    all_cols = list(COLUMNS)
    for k in sorted(row.keys()):
        if k not in all_cols:
            all_cols.append(k)

    with open(CSV_FILE, 'a', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=all_cols, extrasaction='ignore')
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

    return count_responses()


def save_to_excel(data):
    """Save to Excel (requires openpyxl). Falls back to CSV if not available."""
    try:
        import openpyxl

        row = flatten_data(data)

        if os.path.exists(EXCEL_FILE):
            wb = openpyxl.load_workbook(EXCEL_FILE)
            ws = wb.active
        else:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = 'Respuestas AWI'
            # Write headers
            all_cols = list(COLUMNS)
            for k in sorted(row.keys()):
                if k not in all_cols:
                    all_cols.append(k)
            for i, col in enumerate(all_cols, 1):
                cell = ws.cell(row=1, column=i, value=col)
                cell.font = openpyxl.styles.Font(bold=True)

        # Find columns from header row
        headers = [ws.cell(row=1, column=i).value for i in range(1, ws.max_column + 1)]
        # Add any new columns
        for k in row.keys():
            if k not in headers:
                headers.append(k)
                ws.cell(row=1, column=len(headers), value=k).font = openpyxl.styles.Font(bold=True)

        # Append row
        new_row = ws.max_row + 1
        for i, h in enumerate(headers, 1):
            ws.cell(row=new_row, column=i, value=row.get(h, ''))

        wb.save(EXCEL_FILE)
        return new_row - 1  # number of data rows

    except ImportError:
        print("  [AVISO] openpyxl no instalado. Usando CSV. Instala con: pip install openpyxl")
        return None


def count_responses():
    """Count total responses in CSV."""
    if not os.path.exists(CSV_FILE):
        return 0
    with open(CSV_FILE, 'r', encoding='utf-8-sig') as f:
        return sum(1 for _ in f) - 1  # minus header


class AWIHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '':
            self.path = '/juego_awi.html'
        return super().do_GET()

    def do_POST(self):
        if self.path == '/api/guardar':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)

            try:
                data = json.loads(body.decode('utf-8'))

                # Save to CSV (always works)
                total_csv = save_to_csv(data)

                # Try to save to Excel too
                total_xl = save_to_excel(data)

                total = total_xl or total_csv
                nombre = data.get('nombre', '?')
                barrio = data.get('barrio', '?')
                score = data.get('eco_score', '?')
                print(f"  [OK] Respuesta #{total}: {nombre} ({barrio}) - Eco Score: {score}")

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'ok': True, 'total': total}).encode())

            except Exception as e:
                print(f"  [ERROR] Error guardando: {e}")
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'ok': False, 'error': str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def log_message(self, format, *args):
        # Only log non-static requests
        if '/api/' in str(args[0]) or args[0].startswith('"GET / '):
            super().log_message(format, *args)


def get_local_ip():
    """Get the local network IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    local_ip = get_local_ip()
    total = count_responses()

    msg = f"""
============================================================
  AWI - Alicante Water Intelligence - Servidor
============================================================

  ENLACE PARA COMPARTIR:
     http://{local_ip}:{PORT}

  Desde este PC:
     http://localhost:{PORT}

  Desde el movil (misma WiFi):
     http://{local_ip}:{PORT}

  Respuestas guardadas hasta ahora: {total}
     Excel: {os.path.abspath(EXCEL_FILE)}
     CSV:   {os.path.abspath(CSV_FILE)}

  Pulsa Ctrl+C para detener el servidor.
============================================================
"""
    sys.stdout.write(msg)
    sys.stdout.flush()

    server = http.server.HTTPServer(('0.0.0.0', PORT), AWIHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\n  Servidor detenido. Total respuestas: {count_responses()}")
        server.server_close()
