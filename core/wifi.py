"""Sincronizar por Wi-Fi (en casa) entre dos UniSync: PC ↔ móvil (Android o iPhone), o PC ↔ PC. Hace lo mismo
que por USB: junta los datos de los dos en ambos sentidos (sincro.py) y, si uno es el Android y el otro tiene una
versión más nueva de la app compilada, se la pasa para instalarla.

Uno **espera** (abre un puerto en la red local solo 2 minutos y enseña su dirección y un código) y el otro **conecta**
escribiendo los dos. Todo va cifrado y autenticado con ese código (core/cifrado.py); 5 intentos fallidos cierran la
espera. Recomendado: que espere el móvil y conecte el PC (así el cortafuegos de Windows no pregunta nada).

Búsqueda automática (para no tener que escribir la dirección): quien espera escucha en el puerto UDP 8775
(PUERTO_ANUNCIO, propio de UniSync) y, cuando alguien de la red pregunta por difusión «¿hay algún UniSync
esperando?», se anuncia: solo dice la app, su versión, el puerto y un nombre genérico («PC», «Android» o «iPhone»).
Nunca el código, que sigue siendo el secreto. Si no aparece nadie, se escribe la dirección como siempre.
"""
import json
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

from . import cifrado, config, sincro

PUERTOS = (8767, 8768, 8769)
PUERTO_ANUNCIO = 8775  # UDP: búsqueda en la red local (Chronify usa otro; 8771/8772 reservados)
ESPERA = 120  # segundos que se queda abierto
MAX_FALLOS = 5
MAX_CUERPO = 300_000_000
MAX_INICIAL = 1_000_000  # antes de la primera petición autenticada
_UNA = threading.Lock()
GANCHOS = {"bloqueo": threading.Lock()}  # web/server.py: que no se fusione a mitad de una revisión
ESTADO = {"esperando": False, "direccion": "", "codigo": "", "hasta": 0, "fallos": 0, "conectando": False,
          "log": [], "error": None, "resultado": None, "apk_listo": None}
_SRV = {"srv": None, "ks": None, "sal": b"", "ultimo_id": 0, "udp": None}


def _version():
    from .actualizar import actual  # el iPhone no lleva el archivo VERSION
    return actual()


def _num(v):
    return tuple(int(x) for x in (str(v).lstrip("v").split(".") + ["0", "0"])[:3] if x.isdigit())


def ip_local():
    """IP de este dispositivo en la red de casa (no envía nada: solo pregunta la ruta)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def _apk_local():
    from .movil import _apk
    return _apk()


# ---------- mensajes: cabecera JSON + "\n" + datos binarios, todo sellado ----------

def _empaquetar(cabecera, carga=b""):
    return json.dumps(cabecera, ensure_ascii=False).encode() + b"\n" + carga


def _desempaquetar(b):
    i = b.index(b"\n")
    return json.loads(b[:i]), b[i + 1:]


# ---------- quien espera ----------

def _atender(cab, carga):
    """Una operación del otro dispositivo. Devuelve (cabecera, carga) de la respuesta."""
    op = cab.get("op")
    if op == "hola":
        return {"version": _version(), "android": config.ANDROID, "ios": config.IOS}, b""
    if op == "datos":
        return {}, sincro.datos()
    if op == "recibir":
        with GANCHOS["bloqueo"]:
            cambios = sincro.recibir(carga)
        return {"cambios": cambios}, b""
    if op == "apk_bajar":  # el Android pide la versión nueva al PC
        apk = _apk_local()
        return ({"ok": True}, apk.read_bytes()) if apk else ({"ok": False}, b"")
    if op == "apk_subir":  # el PC pasa la versión nueva al Android: se instala con un botón
        if not config.ANDROID:
            return {"ok": False}, b""
        (config.DATOS / "apk").mkdir(exist_ok=True)
        (config.DATOS / "apk" / "UniSync.apk").write_bytes(carga)
        ESTADO["apk_listo"] = cab.get("version")
        return {"ok": True}, b""
    if op == "fin":
        ESTADO["resultado"] = {"aqui": cab.get("alli", []), "alli": cab.get("aqui", []), "t": time.strftime("%d/%m %H:%M")}
        threading.Timer(0.5, parar).start()  # después de contestar
        return {"ok": True}, b""
    raise ValueError("operación desconocida")


class _Manejador(BaseHTTPRequestHandler):
    timeout = 30  # quien abre una conexión y no manda nada no deja esperando a la buena (va de una en una)

    def log_message(self, *a):
        pass

    def _responder(self, codigo, cuerpo, tipo="application/octet-stream"):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path == "/wifi/sal" and ESTADO["esperando"]:  # la sal no es secreta
            return self._responder(200, json.dumps({"sal": _SRV["sal"].hex()}).encode(), "application/json")
        self._responder(404, b"")

    def do_POST(self):
        # Una petición cada vez (el protocolo va por turnos): nadie de la red puede llenar la memoria con muchas a la vez.
        with _UNA:
            self._post()

    def _post(self):
        n = int(self.headers.get("Content-Length") or 0)
        # Hasta que llegue la primera petición con el código bueno, solo cuerpos pequeños (el "hola" ocupa poco).
        tope = MAX_CUERPO if _SRV["ultimo_id"] else MAX_INICIAL
        if self.path != "/wifi" or not ESTADO["esperando"] or not 0 < n <= tope or time.time() > ESTADO["hasta"]:
            return self._responder(404, b"")
        ks = _SRV["ks"]
        if not ks:
            return self._responder(404, b"")
        try:
            cab, carga = _desempaquetar(cifrado.abrir(ks, b"c", self.rfile.read(n)))
        except ValueError:
            ESTADO["fallos"] += 1
            if ESTADO["fallos"] >= MAX_FALLOS:
                ESTADO["error"] = "Demasiados intentos con un código incorrecto: se ha cerrado la espera"
                threading.Thread(target=parar, daemon=True).start()
            return self._responder(403, b"")
        # contra repeticiones: cada petición lleva un número mayor que la anterior y la hora
        ts = cab.get("ts")
        if not isinstance(cab.get("id"), int) or cab["id"] <= _SRV["ultimo_id"] or not isinstance(ts, (int, float)) \
                or abs(time.time() - ts) > 300:
            return self._responder(409, b"")
        _SRV["ultimo_id"] = cab["id"]
        ESTADO["hasta"] = max(ESTADO["hasta"], time.time() + 60)  # mientras se sincroniza no se corta
        try:
            rc, rcarga = _atender(cab, carga)
            rc["id"] = cab["id"]
        except Exception as e:  # noqa: BLE001 — se le cuenta al otro lado
            rc, rcarga = {"id": cab["id"], "error": str(e)}, b""
        self._responder(200, cifrado.sellar(ks, b"s", _empaquetar(rc, rcarga)))


def esperar():
    """Abre la espera (2 min): devuelve el estado con la dirección y el código que hay que escribir en el otro."""
    parar()
    codigo, sal = cifrado.codigo_nuevo(), secrets.token_bytes(16)
    _SRV.update(ks=cifrado.claves(codigo, sal), sal=sal, ultimo_id=0)
    for puerto in PUERTOS:
        try:
            srv = ThreadingHTTPServer(("0.0.0.0", puerto), _Manejador)
            break
        except OSError:
            continue
    else:
        raise RuntimeError("No hay ningún puerto libre para esperar la conexión")
    _SRV["srv"] = srv
    ESTADO.update(esperando=True, direccion=f"{ip_local()}:{puerto}", codigo=codigo, hasta=time.time() + ESPERA,
                  fallos=0, error=None, resultado=None, log=[])
    threading.Thread(target=srv.serve_forever, daemon=True, name="wifi").start()
    threading.Thread(target=_vigilar, daemon=True).start()
    _anunciar(puerto)
    return estado()


def _vigilar():
    while ESTADO["esperando"]:
        if time.time() > ESTADO["hasta"]:
            if not ESTADO["resultado"]:
                ESTADO["error"] = ESTADO["error"] or "Se acabó el tiempo sin que se conectara nadie"
            parar()
            return
        time.sleep(1)


def parar():
    srv, udp = _SRV["srv"], _SRV["udp"]
    _SRV.update(srv=None, ks=None, udp=None)
    if udp:
        try:
            udp.close()
        except OSError:
            pass
    ESTADO.update(esperando=False, codigo="")
    if srv:
        srv.shutdown()
        srv.server_close()


def estado():
    return {**{k: v for k, v in ESTADO.items() if k != "hasta"},
            "quedan": max(0, int(ESTADO["hasta"] - time.time())) if ESTADO["esperando"] else 0}


# ---------- búsqueda en la red local (UDP) ----------

def _nombre():
    return "iPhone" if config.IOS else "Android" if config.ANDROID else "PC"


def _anuncio(puerto):
    """Lo único que se cuenta a la red: ni el código ni nada personal."""
    return json.dumps({"app": "unisync", "version": _version(), "puerto": puerto, "nombre": _nombre()}).encode()


def _anunciar(puerto):
    """Mientras se espera, contesta a quien pregunte en PUERTO_ANUNCIO. Si el puerto está ocupado (otro programa),
    no pasa nada: se puede conectar escribiendo la dirección."""
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        u.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        u.bind(("", PUERTO_ANUNCIO))
        u.settimeout(1)
    except OSError:
        u.close()
        return
    _SRV["udp"] = u

    def bucle():
        while ESTADO["esperando"] and _SRV["udp"] is u:
            try:
                datos, quien = u.recvfrom(512)
            except socket.timeout:
                continue
            except OSError:
                return
            try:
                q = json.loads(datos.decode())
                if q.get("app") == "unisync" and q.get("op") == "busco":
                    u.sendto(_anuncio(puerto), quien)
            except (ValueError, UnicodeDecodeError, AttributeError, OSError):
                continue  # cualquier otra cosa de la red se ignora
        try:
            u.close()
        except OSError:
            pass
    threading.Thread(target=bucle, daemon=True, name="wifi-anuncio").start()


def _destinos():
    """A dónde se pregunta: difusión general y la de la red de casa (192.168.1.255…)."""
    ip = ip_local()
    ds = [("255.255.255.255", PUERTO_ANUNCIO)]
    if ip.count(".") == 3 and not ip.startswith("127."):
        ds.append((ip.rsplit(".", 1)[0] + ".255", PUERTO_ANUNCIO))
    return ds


def buscar(segundos=2.5):
    """Busca UniSync esperando en la red local. Devuelve [{direccion, nombre, version}] (vacía si no hay ninguno
    o la red no deja difundir: entonces se escribe la dirección a mano)."""
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    vistos = {}
    try:
        u.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        u.bind(("", 0))
        pregunta = json.dumps({"app": "unisync", "op": "busco"}).encode()
        fin, siguiente = time.time() + segundos, 0
        while time.time() < fin:
            if time.time() >= siguiente:  # se pregunta varias veces por si se pierde algún paquete
                for d in _destinos():
                    try:
                        u.sendto(pregunta, d)
                    except OSError:
                        pass
                siguiente = time.time() + 0.8
            u.settimeout(max(0.05, min(0.3, fin - time.time())))
            try:
                datos, (ip, _) = u.recvfrom(512)
                a = json.loads(datos.decode())
            except socket.timeout:
                continue
            except (ValueError, UnicodeDecodeError):
                continue
            if not isinstance(a, dict) or a.get("app") != "unisync" or not isinstance(a.get("puerto"), int) \
                    or not 0 < a["puerto"] < 65536:
                continue
            d = f"{ip}:{a['puerto']}"
            vistos[d] = {"direccion": d, "nombre": str(a.get("nombre") or "")[:20], "version": str(a.get("version") or "")[:20]}
    except OSError:
        pass
    finally:
        u.close()
    return list(vistos.values())


# ---------- quien conecta ----------

def conectar(direccion, codigo, log=print):
    """Sincroniza con el dispositivo que espera en 'direccion' (IP:puerto). Sin dirección, lo busca en la red
    (tiene que haber uno solo esperando). Devuelve {aqui, alli, t}."""
    direccion = (direccion or "").strip().removeprefix("http://").rstrip("/")
    if not direccion:
        log("Buscando en tu red…")
        hay = buscar()
        if not hay:
            raise RuntimeError("No encuentro ningún UniSync esperando en tu red: escribe la dirección que enseña el otro")
        if len(hay) > 1:
            raise RuntimeError("Hay más de un UniSync esperando: elige cuál")
        direccion = hay[0]["direccion"]
    if ":" not in direccion:
        direccion += f":{PUERTOS[0]}"
    base = f"http://{direccion}"
    log(f"Conectando con {direccion}…")
    try:
        with urlopen(base + "/wifi/sal", timeout=10) as r:
            sal = bytes.fromhex(json.load(r)["sal"])
    except OSError:
        raise RuntimeError(f"No encuentro UniSync esperando en {direccion}: comprueba la dirección, que los dos estéis "
                           "en el mismo Wi-Fi y que el otro siga esperando")
    ks = cifrado.claves(codigo, sal)
    contador = [int(time.time() * 1000)]

    def pedir(op, extra=None, carga=b"", timeout=120):
        contador[0] += 1
        cab = {"op": op, "id": contador[0], "ts": time.time(), **(extra or {})}
        req = Request(base + "/wifi", data=cifrado.sellar(ks, b"c", _empaquetar(cab, carga)), method="POST",
                      headers={"Content-Type": "application/octet-stream"})
        try:
            with urlopen(req, timeout=timeout) as r:
                rc, rcarga = _desempaquetar(cifrado.abrir(ks, b"s", r.read()))
        except OSError as e:
            if getattr(e, "code", None) == 403:
                raise RuntimeError("Código incorrecto")
            raise RuntimeError(f"Se cortó la conexión ({e})")
        if rc.get("id") != cab["id"]:
            raise RuntimeError("Respuesta que no corresponde a la petición")
        if rc.get("error"):
            raise RuntimeError(f"El otro dispositivo dice: {rc['error']}")
        return rc, rcarga

    otro, _ = pedir("hola")
    log("Leyendo sus datos…")
    _, b = pedir("datos", timeout=300)
    with GANCHOS["bloqueo"]:
        aqui = sincro.recibir(b)
    log("Pasándole los datos juntos…")
    alli = pedir("recibir", carga=sincro.datos(), timeout=300)[0].get("cambios", [])

    # versión de la app: el Android recibe la más nueva compilada en el PC y se instala con un botón
    mia, suya = _num(_version()), _num(otro.get("version", "0"))
    apk = None if config.MOVIL else _apk_local()
    if otro.get("android") and apk and mia > suya:
        log(f"Pasándole UniSync {_version()}…")
        pedir("apk_subir", {"version": _version()}, apk.read_bytes(), timeout=600)
        alli.insert(0, f"UniSync {_version()} (pulsa Instalar allí)")
    elif config.ANDROID and not otro.get("android") and not otro.get("ios") and suya > mia:
        log(f"Trayendo UniSync {otro['version']}…")
        rc, datos_apk = pedir("apk_bajar", timeout=600)
        if rc.get("ok") and datos_apk:
            (config.DATOS / "apk").mkdir(exist_ok=True)
            (config.DATOS / "apk" / "UniSync.apk").write_bytes(datos_apk)
            ESTADO["apk_listo"] = otro["version"]
            aqui.insert(0, f"UniSync {otro['version']} (pulsa Instalar)")

    pedir("fin", {"aqui": aqui, "alli": alli})
    return {"aqui": aqui, "alli": alli, "t": time.strftime("%d/%m %H:%M")}
