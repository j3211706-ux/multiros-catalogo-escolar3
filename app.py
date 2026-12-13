import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATE_PATH = BASE_DIR / "templates" / "index.html"

CONFIG_SISTEMA = {
    "nombre_negocio": "Multiros & Creativo",
    "eslogan": "Láminas, impresiones, investigaciones, transcripciones y útiles",
    "tasa_referencia": 938.40,
    "fecha_actualizacion": "2026-12-07",
    "moneda_principal": "USD",
    "moneda_local": "Bs.",
    "telefono_whatsapp": "584122891280",  # 58 + número sin 0 inicial para wa.me
    "telefonos_contacto": "0412-2891280 / 0414-7429559 / 0414-1778188",
    "mensaje_promo": "¡Promoción escolar! Combos de impresión + láminas y útiles al mejor precio",
}

CATALOGO_ITEMS = [
    {
        "id": "SRV-IMP-01",
        "tipo": "servicio",
        "categoria": "Impresión",
        "nombre": "Impresión B/N y Color",
        "descripcion": "Papel bond carta u oficio nítido para guías, tareas y trabajos.",
        "precio_base_usd": 0.21,
        "unidad": "página",
        "imagen": "/static/img/impresion.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1562564055-71e051d33c19?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-sky-100 text-sky-700",
        "stock": None,
        "opciones": [
            {"id": "bn", "etiqueta": "Blanco y Negro", "recargo_usd": 0.00},
            {"id": "color", "etiqueta": "A Color", "recargo_usd": 0.25},
            {"id": "oficio", "etiqueta": "Hoja Oficio", "recargo_usd": 0.08},
        ],
    },
    {
        "id": "SRV-LAM-01",
        "tipo": "servicio",
        "categoria": "Láminas",
        "nombre": "Lámina Tríptico / Exposición",
        "descripcion": "Estructura tríptica ilustrada con títulos llamativos y detalles coloridos para exposiciones.",
        "precio_base_usd": 5.50,
        "unidad": "lámina",
        "imagen": "/static/img/lamina_2.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-amber-100 text-amber-800",
        "stock": None,
        "opciones": [
            {"id": "sencilla", "etiqueta": "Sencilla (Texto + Título)", "recargo_usd": 0.00},
            {"id": "ilustrada", "etiqueta": "Full Color con Dibujos", "recargo_usd": 1.50},
            {"id": "cartulina", "etiqueta": "En Cartulina Doble", "recargo_usd": 1.00},
        ],
    },
    {
        "id": "SRV-LAM-02",
        "tipo": "servicio",
        "categoria": "Láminas",
        "nombre": "Lámina Mural / Geografía e Historia",
        "descripcion": "Lámina escolar con mapas, esquemas y figuras decoradas lista para presentar.",
        "precio_base_usd": 6.00,
        "unidad": "lámina",
        "imagen": "/static/img/lamina_3.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-amber-100 text-amber-800",
        "stock": None,
        "opciones": [
            {"id": "sencilla", "etiqueta": "Sencilla (Texto + Título)", "recargo_usd": 0.00},
            {"id": "ilustrada", "etiqueta": "Full Color con Dibujos", "recargo_usd": 1.50},
            {"id": "cartulina", "etiqueta": "En Cartulina Doble", "recargo_usd": 1.00},
        ],
    },
    {
        "id": "SRV-LAM-03",
        "tipo": "servicio",
        "categoria": "Láminas",
        "nombre": "Lámina Reglamento del Salón",
        "descripcion": "Cartelera escolar colorida con normas ilustradas y detalles en foami para aulas.",
        "precio_base_usd": 6.00,
        "unidad": "lámina",
        "imagen": "/static/img/lamina_reglamento.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-amber-100 text-amber-800",
        "stock": None,
        "opciones": [
            {"id": "sencilla", "etiqueta": "Sencilla (Texto + Título)", "recargo_usd": 0.00},
            {"id": "ilustrada", "etiqueta": "Full Color con Dibujos", "recargo_usd": 1.50},
            {"id": "cartulina", "etiqueta": "En Cartulina Doble", "recargo_usd": 1.00},
        ],
    },
    {
        "id": "SRV-LAM-04",
        "tipo": "servicio",
        "categoria": "Láminas",
        "nombre": "Álbum / Portafolio Escolar Decorado",
        "descripcion": "Portada y presentación creativa con ilustraciones y acabados alegres para entregas escolares.",
        "precio_base_usd": 5.50,
        "unidad": "álbum",
        "imagen": "/static/img/album_4.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-amber-100 text-amber-800",
        "stock": None,
        "opciones": [
            {"id": "sencilla", "etiqueta": "Sencilla (Texto + Título)", "recargo_usd": 0.00},
            {"id": "ilustrada", "etiqueta": "Full Color con Dibujos", "recargo_usd": 1.50},
            {"id": "cartulina", "etiqueta": "En Cartulina Doble", "recargo_usd": 1.00},
        ],
    },
    {
        "id": "SRV-INV-01",
        "tipo": "servicio",
        "categoria": "Investigación",
        "nombre": "Investigación Académica",
        "descripcion": "Portada, introducción, desarrollo, conclusión y bibliografía.",
        "precio_base_usd": 2.50,
        "unidad": "trabajo",
        "imagen": "/static/img/investigacion.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-emerald-100 text-emerald-700",
        "stock": None,
        "opciones": [
            {"id": "liceo", "etiqueta": "Nivel Liceo / Básica", "recargo_usd": 0.00},
            {"id": "uni", "etiqueta": "Nivel Universitario (APA)", "recargo_usd": 2.50},
            {"id": "impreso", "etiqueta": "Incluir Impresión y Carpeta", "recargo_usd": 1.50},
        ],
    },
    {
        "id": "SRV-TRA-01",
        "tipo": "servicio",
        "categoria": "Transcripción",
        "nombre": "Transcripción de Documentos",
        "descripcion": "Pasamos fotos, cuadernos o PDF a Word limpio y ordenado.",
        "precio_base_usd": 0.45,
        "unidad": "página",
        "imagen": "/static/img/transcripcion.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-rose-100 text-rose-700",
        "stock": None,
        "opciones": [
            {"id": "normal", "etiqueta": "Texto Corrido", "recargo_usd": 0.00},
            {"id": "tablas", "etiqueta": "Con Tablas o Fórmulas", "recargo_usd": 0.20},
            {"id": "express", "etiqueta": "Entrega Express (Hoy)", "recargo_usd": 0.30},
        ],
    },
    {
        "id": "UTI-CUA-01",
        "tipo": "producto",
        "categoria": "Útiles",
        "nombre": "Cuaderno Empastado 100H",
        "descripcion": "Una línea, tapas resistentes y colores alegres.",
        "precio_base_usd": 1.80,
        "unidad": "unidad",
        "imagen": "/static/img/cuadernos_utiles.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1531346878377-a5be20888e57?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-violet-100 text-violet-700",
        "stock": 24,
        "opciones": [],
    },
    {
        "id": "UTI-MAR-01",
        "tipo": "producto",
        "categoria": "Útiles",
        "nombre": "Marcadores Punta Fina x12",
        "descripcion": "Colores intensos para subrayar y decorar láminas.",
        "precio_base_usd": 2.20,
        "unidad": "estuche",
        "imagen": "/static/img/set_utiles.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513542789411-b6a5d4f31634?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-orange-100 text-orange-700",
        "stock": 15,
        "opciones": [],
    },
    {
        "id": "UTI-CUA-02",
        "tipo": "producto",
        "categoria": "Útiles",
        "nombre": "Cuadernos Escolares Ilustrados",
        "descripcion": "Portadas alegres y coloridas, ideales para primaria y liceo.",
        "precio_base_usd": 1.80,
        "unidad": "unidad",
        "imagen": "/static/img/cuadernos_utiles.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1531346878377-a5be20888e57?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-violet-100 text-violet-700",
        "stock": 20,
        "opciones": [],
    },
    {
        "id": "UTI-PIN-01",
        "tipo": "producto",
        "categoria": "Útiles",
        "nombre": "Lápices de Grafito y Set de Pinceles",
        "descripcion": "Lápices resistentes y pinceles para dibujo, tareas y láminas.",
        "precio_base_usd": 2.50,
        "unidad": "set",
        "imagen": "/static/img/set_utiles.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513542789411-b6a5d4f31634?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-amber-100 text-amber-800",
        "stock": 12,
        "opciones": [],
    },
    {
        "id": "UTI-VAR-01",
        "tipo": "producto",
        "categoria": "Útiles",
        "nombre": "Combo Útiles (Lápices, Pinceles y Marcador)",
        "descripcion": "Artículos prácticos listos para actividades escolares y manualidades.",
        "precio_base_usd": 3.00,
        "unidad": "combo",
        "imagen": "/static/img/set_utiles.jpg",
        "imagen_respaldo": "https://images.unsplash.com/photo-1513542789411-b6a5d4f31634?auto=format&fit=crop&w=400&q=80",
        "badgeColor": "bg-orange-100 text-orange-700",
        "stock": 10,
        "opciones": [],
    },
]

class CatalogoHandler(BaseHTTPRequestHandler):
    def _enviar_texto(self, codigo, contenido, mime="text/plain; charset=utf-8"):
        data = contenido.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _resolver_estatico(self, ruta):
        rel_path = ruta[len("/static/"):]
        archivo = (STATIC_DIR / rel_path).resolve()
        # Evita salida fuera de la carpeta static
        if STATIC_DIR.resolve() not in archivo.parents and archivo != STATIC_DIR.resolve():
            return None, 403, "Acceso denegado"
        if not archivo.exists() or not archivo.is_file():
            return None, 404, "Archivo estático no encontrado"

        tipo_mime, _ = mimetypes.guess_type(str(archivo))
        if not tipo_mime:
            tipo_mime = "application/octet-stream"
        if tipo_mime.startswith("text/") or tipo_mime in ("application/javascript", "application/json"):
            tipo_mime += "; charset=utf-8"

        return archivo, 200, tipo_mime

    def do_HEAD(self):
        ruta = unquote(self.path.split("?")[0])

        if ruta == "/":
            if not TEMPLATE_PATH.exists():
                self.send_response(404)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()

        elif ruta == "/api/catalogo":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()

        elif ruta.startswith("/static/"):
            archivo, codigo, info_mime = self._resolver_estatico(ruta)
            if archivo is None:
                self.send_response(codigo)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", info_mime)
            self.send_header("Content-Length", str(archivo.stat().st_size))
            self.end_headers()

        else:
            self.send_response(404)
            self.end_headers()

    def do_GET(self):
        ruta = unquote(self.path.split("?")[0])

        if ruta == "/":
            if not TEMPLATE_PATH.exists():
                self._enviar_texto(404, "No se encontró templates/index.html")
                return
            html = TEMPLATE_PATH.read_text(encoding="utf-8")
            self._enviar_texto(200, html, "text/html; charset=utf-8")

        elif ruta == "/api/catalogo":
            payload = json.dumps(
                {"config": CONFIG_SISTEMA, "items": CATALOGO_ITEMS},
                ensure_ascii=False
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        elif ruta.startswith("/static/"):
            archivo, codigo, tipo_mime = self._resolver_estatico(ruta)
            if archivo is None:
                self._enviar_texto(codigo, tipo_mime)
                return

            data = archivo.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", tipo_mime)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        else:
            self._enviar_texto(404, "Ruta no encontrada")

    def log_message(self, format, *args):
        print(f"[HTTP] {self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "5000"))
    servidor = ThreadingHTTPServer(("0.0.0.0", puerto), CatalogoHandler)
    print(f"Servidor activo en http://localhost:{puerto} (red local y nube)", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.", flush=True)
    finally:
        servidor.server_close()