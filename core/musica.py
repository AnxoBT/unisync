"""Música de fondo del resumen del año a pantalla completa: el fragmento de 30 s (gratuito y sin cuenta) de la banda
sonora o el opening de la peli, serie, anime o manga protagonista de cada pantalla, buscado en el catálogo público de
iTunes.

Estricto: solo vale un disco que sea claramente la banda sonora de ESA obra (el nombre del disco, quitando «Original
Motion Picture Soundtrack» y demás, es el título de la obra, como mucho con «Season 2», «Vol. 1»…) y, si se sabe el
año de la obra, publicado cerca de él. Las versiones (piano, lofi, covers «From "…"», recopilatorios) no cuentan. Si
no hay nada seguro, no suena nada nuevo: mejor menos música que música equivocada.

El manga no tiene banda sonora: suena el opening de su anime (la adaptación más conocida en AniList), si lo hay.
Con el id de AniList se piden a AniList sus títulos (inglés y romaji) y el año, para buscar mejor.

Solo se busca el título (nada más tuyo) y una vez: caché musica.json (clave → {url, trackName, artistName, artworkUrl}
del tema de iTunes, o "" si no hay nada que cuadre), versionada: al cambiar el criterio se rehace. Sin red no se
guarda nada (se vuelve a probar otro día).
"""
import re
import threading
import unicodedata
import urllib.parse

from .config import cache_json, save_cache
from .http import call

CACHE = "musica.json"
VERSION = 2  # sube al cambiar el criterio: las búsquedas guardadas con el de antes se rehacen
BUSCA = "https://itunes.apple.com/search?{}"
DISCO = "https://itunes.apple.com/lookup?{}"
TIPOS = ("peli", "serie", "anime", "manga")
ANIME_DE_VERDAD = {"TV", "TV_SHORT", "ONA", "OVA", "MOVIE"}
_LOCK = threading.Lock()

# lo que dice que un disco es una banda sonora
MARCA = re.compile(r"soundtrack|original score|\bscore\b|music from|motion picture|original series|television|\btv series\b|"
                   r"\bost\b|\bop\b|opening|\bfilm\b|\bmovie\b|\banime\b|サウンドトラック|オリジナル", re.I)
# lo que dice que es una versión de otro (piano, lofi, covers…) o un recopilatorio
VERSION_DE = re.compile(r"\bpiano\b|lo-?fi|\bcover|\bremix|\b8.?bit|music box|orchestral version|\bepic\b|\brap\b|"
                        r"\bacoustic\b|\bmedley\b|\bkaraoke\b|\btribute\b|\binspired by\b|\bplays\b|\bcollection\b|"
                        r"\bgreatest\b|\bbest of\b|\bhits\b|\bthemes\b|\(live\)|\[live\]|from \"|from “|\bgym\b|\bworkout\b", re.I)
# lo que sobra en el nombre de un disco para quedarse con el de la obra
SOBRA = re.compile(r"\b(the )?(original )?(motion picture|television|tv|netflix|hbo|amazon|apple tv\+?|disney\+?|hulu)?"
                   r" ?(original )?(series |anime )?(soundtracks?|score|music|ost)( from| for| of)?"
                   r"( the| an?)?( original)?( netflix| hbo| amazon| apple tv| disney| hulu)?( original)?"
                   r"( motion picture| television| tv| film| movie| series| anime)*( series| soundtrack| score)?\b|"
                   r"^(tv )?anime |\b(single|ep|deluxe( edition| version)?|expanded edition|complete edition|remastered|"
                   r"original soundtrack|music from the motion picture)\b", re.I)
# «Season 2», «Vol. 1», «Part 2», «2»…: lo que puede seguir al título en el disco de una serie
TRAS = re.compile(r"^((the )?(final )?(season|series|vol|volume|part|pt|chapter|book|temporada|cour|arc)? ?([0-9]+|[ivx]+)?"
                  r"( (season|part|pt|cour))?( [0-9]+)?)?$")


def _norm(s):
    """minúsculas, sin acentos ni signos: «Pan's Labyrinth» → «pans labyrinth»."""
    s = str(s or "")
    s = re.sub(r"['’`´]", "", s.replace("&", " and "))  # «Journey’s» y «Journey's», iguales
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def _sin_articulo(s):
    return re.sub(r"^(the|a|an) ", "", s)


def _nucleo(disco):
    """El nombre de la obra en el de un disco: «Up (Soundtrack from the Motion Picture)» → «up»;
    «"Attack on Titan" Season 3 (Original Soundtrack)» → «attack on titan season 3»."""
    s = re.sub(r"\s+-\s+(single|ep)\s*$", "", str(disco or ""), flags=re.I)
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)
    s = _norm(s)
    for _ in range(2):
        s = " ".join(SOBRA.sub(" ", s).split())
    return s


def _es_de(variante, disco):
    """El disco es de esa obra: su nombre (sin las marcas de banda sonora) es el título, como mucho con «Season 2»…"""
    n, v = _sin_articulo(_nucleo(disco)), _sin_articulo(_norm(variante))
    if not v or not n.startswith(v):
        return False
    return bool(TRAS.match(n[len(v):].strip()))


def _anio(r):
    try:
        return int(str(r.get("releaseDate") or "")[:4])
    except ValueError:
        return None


def _vale(r, variantes, tipo, anio):
    """¿Es este resultado de iTunes (una canción) la banda sonora segura de la obra? 0 = no; si sí, una nota (más = mejor)."""
    disco, pista = r.get("collectionName") or "", r.get("trackName") or ""
    if not r.get("previewUrl") or VERSION_DE.search(disco) or VERSION_DE.search(pista):
        return 0
    genero = (r.get("primaryGenreName") or "").lower()
    if tipo in ("anime", "manga") and re.search(r"live.action|netflix (original )?series|\bhbo\b", disco, re.I):
        return 0  # la serie de imagen real del mismo título no es el anime
    bso = bool(MARCA.search(disco)) or genero in ("soundtrack", "original score", "anime")
    if not bso:
        return 0
    a = _anio(r)
    if anio and a:
        if tipo == "peli" and abs(a - anio) > 2:
            return 0
        if tipo != "peli" and a < anio - 1:
            return 0
    elif anio and not a:
        return 0
    nota = 0
    single = re.search(r"\s-\s(single|ep)\s*$", disco, re.I)
    if any(_es_de(v, disco) for v in variantes):  # «Up (Original Motion Picture Soundtrack)»
        if single:
            return 0  # la banda sonora de verdad es un disco, no un single: suele ser una versión de alguien
        nota = 3
    elif tipo in ("anime", "manga") and single:
        # el single del opening: «We Are! (ONE PIECE Opening Theme) - Single», del año en que se estrenó, y la canción
        # con su nombre (las versiones de otros llevan en el título «Opening 2», el nombre del anime…)
        par = " ".join(re.findall(r"[(\[]([^)\]]*)[)\]]", disco))
        if (re.search(r"opening theme|\bop theme|オープニング", par, re.I) and genero == "anime" and anio and a and abs(a - anio) <= 1
                and not re.search(r"opening|\bop\b", pista, re.I)
                and not any(_norm(v) in _norm(pista) for v in variantes if _norm(v))
                and any(re.search(rf"(^| ){re.escape(_norm(v))}( |$)", _norm(par)) for v in variantes if _norm(v))):
            nota = 4  # en el anime, lo primero es el opening
    if not nota:
        return 0
    if genero in ("soundtrack", "original score", "anime"):
        nota += 1
    return nota


def _datos(r):
    """Lo que se enseña mientras suena: el tema de iTunes (título y artista) y su portada."""
    arte = r.get("artworkUrl100") or r.get("artworkUrl60") or ""
    return {"url": r["previewUrl"], "trackName": r.get("trackName") or "", "artistName": r.get("artistName") or "",
            "artworkUrl": arte.replace("100x100bb", "200x200bb")}


def _rango(p, variantes, tipo):
    """Lo bien que representa una pista a su banda sonora (menos = mejor): «Main Title», el opening, la que se llama
    como la obra; luego un «Theme» de la obra, una «Suite»…; luego la primera del disco; luego las demás."""
    n = p.get("trackName") or ""
    limpio = _norm(re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", n))
    if tipo in ("anime", "manga") and re.search(r"opening|\bop\b|tv size|tv version", n, re.I):
        return 0
    if re.search(r"main title|main theme|title theme|opening title|title sequence|opening credits", n, re.I):
        return 0
    if any(limpio == _norm(v) for v in variantes):
        return 0
    if re.search(r"\btheme\b", n, re.I) and any(_norm(v) in _norm(n) for v in variantes):
        return 1
    if re.search(r"\bsuite\b|prologue|overture|opening", n, re.I):
        return 2
    if re.search(r"\btheme\b", n, re.I):  # «Theme for Aragorn and Arwen»: el de un personaje, después de la primera
        return 4
    return 3 if (p.get("trackNumber") or 99) == 1 and (p.get("discNumber") or 1) == 1 else 9


def _pista(pistas, variantes, tipo):
    """De las pistas de un disco, la que lo representa (ver _rango)."""
    pistas = [p for p in pistas if p.get("previewUrl")]
    return min(pistas, key=lambda p: (_rango(p, variantes, tipo), p.get("discNumber") or 1, p.get("trackNumber") or 99), default=None)


class _SinRed(Exception):
    pass


def _get(url):
    s, d = call("GET", url, retries=2, delay=0.3, timeout=15)
    if s != 200:  # sin red o iTunes frenando (403/429): no se apunta nada, se prueba otro día
        raise _SinRed
    return d if isinstance(d, dict) else {}


def _variantes(titulos, tipo, anio):
    """Los títulos con los que buscar: tal cual y, en series y anime (o con el año para comprobar), sin el subtítulo."""
    out = []
    for t in titulos:
        t = re.sub(r"\s*\(\d{4}\)\s*$", "", str(t or "")).strip()
        for v in (t, re.split(r"\s*[:–—]\s+|\s+-\s+", t)[0] if tipo != "peli" or anio else t):
            if len(_norm(v)) >= 2 and _norm(v) not in [_norm(x) for x in out]:
                out.append(v)
    return out[:4]


def _anilist(al, tipo):
    """Del id de AniList: ([títulos], año) del anime; del de un manga, los de su anime (la adaptación más conocida)."""
    from . import anilist
    campos = "title{ english romaji } startDate{ year } format popularity"
    if tipo == "manga":
        q = ("query($i:Int){ Media(id:$i, type:MANGA){ relations{ edges{ relationType node{ id type " + campos + " } } } } }")
        try:
            d = anilist.gql(q, {"i": int(al)}, con_token=False)["Media"]
        except (RuntimeError, ValueError, TypeError, KeyError):
            return None
        except OSError:
            raise _SinRed
        xs = [e["node"] for e in (d.get("relations") or {}).get("edges") or []
              if e.get("relationType") == "ADAPTATION" and e["node"].get("type") == "ANIME" and e["node"].get("format") in ANIME_DE_VERDAD]
        if not xs:
            return [], None
        m = max(xs, key=lambda n: n.get("popularity") or 0)
    else:
        try:
            m = anilist.gql("query($i:Int){ Media(id:$i, type:ANIME){ " + campos + " } }", {"i": int(al)}, con_token=False)["Media"]
        except (RuntimeError, ValueError, TypeError, KeyError):
            return None
        except OSError:
            raise _SinRed
    t = m.get("title") or {}
    return [x for x in (t.get("english"), t.get("romaji")) if x], (m.get("startDate") or {}).get("year")


def _buscar(titulos, tipo, anio):
    """El tema de la banda sonora (o el opening) que cuadra seguro, o None."""
    variantes = _variantes(titulos, tipo, anio)
    extras = ("opening", "soundtrack") if tipo in ("anime", "manga") else ("soundtrack",)
    vistos, notas = set(), []
    for v in variantes[:3]:
        for extra in extras:
            q = urllib.parse.urlencode({"term": f"{v} {extra}", "media": "music", "entity": "song", "limit": 50})
            res = [r for r in _get(BUSCA.format(q)).get("results") or [] if r.get("trackId") not in vistos]
            vistos.update(r.get("trackId") for r in res)
            notas += [(n, r) for r in res for n in [_vale(r, variantes, tipo, anio)] if n]
        if not notas:
            continue
        # el disco mejor puntuado; a igualdad, el que trae su tema principal, el más cercano al año y con más pistas
        discos = {}
        for n, r in notas:
            discos.setdefault(r.get("collectionId") or r.get("collectionName"), []).append((n, r))

        def orden(xs):
            n, r = xs[0]
            a = _anio(r)
            return (-n, min(_rango(x, variantes, tipo) for _, x in xs), abs(a - anio) if anio and a else 0, -len(xs))
        mejor = sorted(discos.values(), key=orden)[0]
        pistas = [r for _, r in mejor]
        if min(_rango(r, variantes, tipo) for r in pistas) > 1 and mejor[0][1].get("collectionId"):
            q = urllib.parse.urlencode({"id": mejor[0][1]["collectionId"], "entity": "song", "limit": 200})
            todas = [r for r in _get(DISCO.format(q)).get("results") or [] if r.get("wrapperType") == "track"]
            pistas = [r for r in todas if r.get("previewUrl") and not VERSION_DE.search(r.get("trackName") or "")] or pistas
        p = _pista(pistas, variantes, tipo)
        if p:
            return _datos(p)
    return None


def buscar_info(titulo, tipo="peli", al=None):
    """El fragmento de 30 s de la música de ese título con el tema que es: {url, trackName, artistName, artworkUrl}
    (url "" si no hay uno que cuadre seguro). al: su id de AniList (anime, o manga: entonces el de su anime)."""
    vacio = {"url": "", "trackName": "", "artistName": "", "artworkUrl": ""}
    t = str(titulo or "").strip()[:120]
    al = str(al or "").strip()
    al = al if al.isdigit() else ""
    if not _norm(t) or tipo not in TIPOS or tipo == "manga" and not al:
        return vacio
    clave = f"{tipo}:{_norm(t)}:{al}"
    with _LOCK:
        c = cache_json(CACHE, {})
        v = c.get(clave) if c.get("_v") == VERSION else None
    if isinstance(v, dict):
        return {**vacio, **v}
    if v == "":
        return vacio
    m = re.search(r"\((\d{4})\)\s*$", t)
    anio = int(m.group(1)) if m else None
    titulos = [t]
    try:
        if al:
            x = _anilist(al, tipo)
            if x is not None:
                ts, a = x
                if tipo == "manga":  # sin anime (o sin saber cuál), nada
                    titulos = ts
                else:
                    titulos += ts
                anio = anio or a
            elif tipo == "manga":
                titulos = []
        info = _buscar(titulos, tipo, anio) if titulos else None
    except _SinRed:
        return vacio  # sin red: no se apunta
    with _LOCK:
        c = cache_json(CACHE, {})
        if c.get("_v") != VERSION:
            c = {"_v": VERSION}
        c[clave] = info or ""
        save_cache(CACHE, c)
    return info or vacio


def buscar(titulo, tipo="peli", al=None):
    """URL del fragmento de 30 s de la música de ese título ("" si no hay una que cuadre)."""
    return buscar_info(titulo, tipo, al)["url"]
