import threading
import asyncio
import io
import os
import pathlib
import psutil
import sys
try:
    import winreg
except ImportError:
    winreg = None
import datetime
import subprocess
import webbrowser
import ctypes
import time
from PIL import ImageGrab
import requests
import json
import re
import random
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

try:
    import flow_knowledge
except ImportError:
    flow_knowledge = None


# ── Configuración ──────────────────────────────────────────────────────────────
BASE_DIR = pathlib.Path(__file__).parent.resolve()
CARPETA_BASE = pathlib.Path.home() / "Flow_Archivos"
CARPETA_BASE.mkdir(exist_ok=True)

app = Flask(__name__, static_folder=str(BASE_DIR / 'static'))
CORS(app)  # Habilitar CORS para permitir solicitudes desde cualquier origen

# ── Importaciones Opcionales para no romper el inicio si falta alguna librería ──
try:
    import pyautogui
    pyautogui.FAILSAFE = False
except ImportError:
    pyautogui = None

try:
    import uiautomation as auto
except ImportError:
    auto = None

try:
    import pytesseract
except ImportError:
    pytesseract = None

# Registrar Tesseract si está en las rutas estándar de Windows
if pytesseract:
    import shutil
    if not shutil.which("tesseract"):
        for ruta in [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]:
            if os.path.exists(ruta):
                pytesseract.pytesseract.tesseract_cmd = ruta
                break

# ── Aplicaciones Registradas ──────────────────────────────────────────────────
def _buscar_office(exe):
    for base in [
        r"C:\Program Files\Microsoft Office\root\Office16",
        r"C:\Program Files (x86)\Microsoft Office\root\Office16",
        r"C:\Program Files\Microsoft Office\Office16",
    ]:
        ruta = os.path.join(base, exe)
        if os.path.exists(ruta):
            return ruta
    return ""

def _buscar_discord():
    base = os.path.expandvars(r"%LOCALAPPDATA%\Discord")
    if os.path.exists(base):
        for carpeta in sorted(os.listdir(base), reverse=True):
            exe = os.path.join(base, carpeta, "Discord.exe")
            if os.path.exists(exe):
                return exe
    return ""

APPS = {
    "chrome":        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "google":        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "firefox":       r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "edge":          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "word":          _buscar_office("WINWORD.EXE"),
    "excel":         _buscar_office("EXCEL.EXE"),
    "powerpoint":    _buscar_office("POWERPNT.EXE"),
    "outlook":       _buscar_office("OUTLOOK.EXE"),
    "discord":       _buscar_discord(),
    "notepad":       "notepad.exe",
    "bloc de notas": "notepad.exe",
    "calculadora":   "calc.exe",
    "paint":         "mspaint.exe",
    "explorador":    "explorer.exe",
    "whatsapp":      os.path.expandvars(r"%LOCALAPPDATA%\WhatsApp\WhatsApp.exe"),
    "spotify":       os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
    "telegram":      os.path.expandvars(r"%APPDATA%\Telegram Desktop\Telegram.exe"),
    "zoom":          os.path.expandvars(r"%APPDATA%\Zoom\bin\Zoom.exe"),
    "vlc":           r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "administrador de tareas": "taskmgr.exe",
}

# ── Funciones de Automatización de PC ──────────────────────────────────────────
def abrir_app(nombre):
    ruta = APPS.get(nombre.lower(), "")
    if ruta and os.path.exists(ruta):
        try:
            subprocess.Popen([ruta])
            return f"Abriendo {nombre}."
        except Exception as e:
            return f"Error al abrir app: {e}"
    try:
        subprocess.Popen(nombre, shell=True)
        return f"Abriendo {nombre}."
    except Exception as e:
        return f"No encontré la aplicación {nombre}. {e}"

def cerrar_app(nombre):
    cerrado = False
    for proc in psutil.process_iter(["name", "pid"]):
        if nombre.lower() in proc.info["name"].lower():
            try:
                proc.kill()
                cerrado = True
            except Exception:
                pass
    return f"{nombre} cerrado." if cerrado else f"No encontré {nombre} ejecutándose."

def control_volumen(accion):
    if not pyautogui:
        return "PyAutoGUI no está disponible para controlar el volumen."
    if any(p in accion for p in ["subir", "aumentar"]):
        for _ in range(5): ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
        return "Volumen subido."
    elif any(p in accion for p in ["bajar", "reducir"]):
        for _ in range(5): ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
        return "Volumen bajado."
    elif "silenciar" in accion:
        ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
        return "Silenciado."
    return "Acción de volumen no reconocida."

def control_pc(accion):
    if "apagar" in accion:
        os.system("shutdown /s /t 10")
        return "Apagando la computadora en 10 segundos."
    elif "reiniciar" in accion:
        os.system("shutdown /r /t 10")
        return "Reiniciando la computadora en 10 segundos."
    elif "cancelar" in accion:
        os.system("shutdown /a")
        return "Apagado cancelado."
    return "Comando de PC no reconocido."

def configurar_inicio_automatico(activar=True):
    try:
        comando = f'"{sys.executable}" "{os.path.abspath(__file__)}"'
        clave = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        if activar:
            winreg.SetValueEx(clave, "Flow", 0, winreg.REG_SZ, comando)
            return "Flow configurado para iniciar con Windows."
        else:
            try:
                winreg.DeleteValue(clave, "Flow")
                return "Inicio automático de Flow desactivado."
            except FileNotFoundError:
                return "Flow no estaba configurado para inicio automático."
            finally:
                winreg.CloseKey(clave)
    except Exception as e:
        return f"No pude configurar el inicio automático. {e}"

# ── Algoritmo de IA Conversacional Híbrido (FlowAI 2.0 / Sonnet Level) ──────────
class FlowAI:
    def __init__(self, memory_file=None):
        if memory_file is None:
            memory_file = CARPETA_BASE / "flow_memory.json"
        self.memory_file = pathlib.Path(memory_file)
        self.config_file = CARPETA_BASE / "flow_config.json"
        self.profile = self.load_memory()
        self.config = self.load_config()
        self.pending_question = None
        self.history = []  # Historial de conversación en memoria (multiturno)
        self.last_provider = "FlowAI Engine"
        self.knowledge_db = flow_knowledge.knowledge_db if flow_knowledge else None
        self.rag_engine = flow_knowledge.rag_engine if flow_knowledge else None

    # ── Persistencia ──────────────────────────────────────────────────────────

    def load_memory(self):
        if self.memory_file.exists():
            try:
                with self.memory_file.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    defaults = {
                        "nombre": "", "edad": "", "gustos": [], "mascota": "",
                        "ciudad": "", "color": "", "comida": "", "miedos": "",
                        "estado_animo": "", "historial_moods": [], "causas_tristeza": [],
                        "profesion": "", "musica": "", "deporte": "", "pelicula": "",
                        "metas": [], "proyectos": [], "relaciones": [], "hechos_clave": [],
                        "avatar_image": "", "avatar_name": "Flow", "avatar_role": "",
                    }
                    for k, v in defaults.items():
                        data.setdefault(k, v)
                    return data
            except Exception as e:
                print(f"Error al cargar memoria: {e}")
        return {
            "nombre": "", "edad": "", "gustos": [], "mascota": "",
            "ciudad": "", "color": "", "comida": "", "miedos": "",
            "estado_animo": "", "historial_moods": [], "causas_tristeza": [],
            "profesion": "", "musica": "", "deporte": "", "pelicula": "",
            "metas": [], "proyectos": [], "relaciones": [], "hechos_clave": [],
            "avatar_image": "", "avatar_name": "Flow", "avatar_role": "",
        }

    def save_memory(self):
        try:
            with self.memory_file.open("w", encoding="utf-8") as f:
                json.dump(self.profile, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error al guardar memoria: {e}")

    def load_config(self):
        if self.config_file.exists():
            try:
                with self.config_file.open("r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "groq_api_key": os.environ.get("GROQ_API_KEY", ""),
            "preferred_provider": "auto",  # auto | ollama | groq | local
            "ollama_url": "http://localhost:11434",
            "ollama_model": "llama3.2"
        }

    def save_config(self):
        try:
            with self.config_file.open("w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error al guardar configuración: {e}")

    # ── Detector de Causas Profundas de Tristeza ─────────────────────────────

    def _detectar_causa_tristeza(self, mensaje):
        t = mensaje.lower()
        causa_detectada = None
        categoria = None

        if re.search(r"\b(se murio|fallecio|perdi a|extra[nñ]o a|muerte de)\s+(?:mi|un|una)?\s*(perr[oa]|gat[oa]|mascota|conej[oa]|pajar[oa]|animalito)", t):
            categoria = "duelo_mascota"
            causa_detectada = f"Pérdida de mascota querida ({mensaje[:80]})"
        elif re.search(r"\b(se murio|fallecio|perdi a|extra[nñ]o a|muerte de)\s+(?:mi|a mi)?\s*(mam[aá]|pap[aá]|herman[oa]|abuel[oa]|amig[oa]|tio|tia|primo|prima|padre|madre)", t):
            categoria = "duelo_persona"
            causa_detectada = f"Pérdida de ser querido ({mensaje[:80]})"
        elif re.search(r"\b(nadie me quiere|nadie me entiende|me siento sol[ao]|estoy sol[ao]|sin amigos|vacio interior|incomprendid[oa])\b", t):
            categoria = "soledad"
            causa_detectada = f"Sentimiento de soledad e incomprensión ({mensaje[:80]})"
        elif re.search(r"\b(me dejo|terminamos|ruptura|me enga[nñ]o|corazon roto|extra[nñ]o a mi ex|me rechazo|no me ama)\b", t):
            categoria = "desamor"
            causa_detectada = f"Desamor o ruptura sentimental ({mensaje[:80]})"
        elif re.search(r"\b(despidieron|perdi el trabajo|reprobe|fracase|sin trabajo|estres academico|burnout|no puedo mas)\b", t):
            categoria = "frustracion_laboral"
            causa_detectada = f"Agotamiento o frustración laboral/académica ({mensaje[:80]})"
        elif re.search(r"\b(soy un fracaso|no sirvo|es mi culpa|me odio|inutil|soy mala persona)\b", t):
            categoria = "culpa_inseguridad"
            causa_detectada = f"Sentimientos de culpa o baja autoestima ({mensaje[:80]})"
        elif re.search(r"\b(derrota|perdio|perdió|argentina|partido|seleccion|fútbol|futbol)\b", t):
            categoria = "deportes"
            causa_detectada = f"Tristeza por derrota deportiva o partido ({mensaje[:80]})"

        if categoria and causa_detectada:
            if "causas_tristeza" not in self.profile or not isinstance(self.profile["causas_tristeza"], list):
                self.profile["causas_tristeza"] = []
            
            if not any(c.get("snippet") == mensaje[:80] for c in self.profile["causas_tristeza"]):
                entry = {
                    "categoria": categoria,
                    "causa": causa_detectada,
                    "snippet": mensaje[:80],
                    "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                self.profile["causas_tristeza"].append(entry)
                self.profile["causas_tristeza"] = self.profile["causas_tristeza"][-15:]
                self.save_memory()

            if self.knowledge_db:
                self.knowledge_db.add_sadness_cause(categoria, mensaje[:120])

        return causa_detectada

    # ── Construcción de Prompt de Sistema Nivel Sonnet 3.5 / Groq 70B ────────

    def build_system_prompt(self, mensaje_usuario=""):
        p = self.profile
        info = []
        if p.get("nombre"): info.append(f"El usuario se llama {p['nombre']}.")
        if p.get("edad"): info.append(f"Tiene {p['edad']} años.")
        if p.get("ciudad"): info.append(f"Vive en {p['ciudad']}.")
        if p.get("profesion"): info.append(f"Su profesión o rol es {p['profesion']}.")
        if p.get("gustos"): info.append(f"Sus hobbies e intereses son: {', '.join(p['gustos'])}.")
        if p.get("mascota"): info.append(f"Tiene una mascota: {p['mascota']}.")
        if p.get("color"): info.append(f"Su color favorito es {p['color']}.")
        if p.get("comida"): info.append(f"Su comida favorita es {p['comida']}.")
        if p.get("musica"): info.append(f"Su música/artista favorito es {p['musica']}.")
        if p.get("deporte"): info.append(f"Su deporte favorito es {p['deporte']}.")
        if p.get("pelicula"): info.append(f"Su película/serie favorita es {p['pelicula']}.")
        if p.get("miedos"): info.append(f"Le teme a {p['miedos']}.")
        if p.get("metas"): info.append(f"Sus metas personales son: {', '.join(p['metas'])}.")
        if p.get("proyectos"): info.append(f"Sus proyectos/estudios actuales: {', '.join(p['proyectos'])}.")
        if p.get("relaciones"): info.append(f"Personas importantes en su vida: {', '.join(p['relaciones'])}.")
        if p.get("hechos_clave"): info.append(f"Hechos clave recordados: {', '.join(p['hechos_clave'])}.")
        if p.get("estado_animo"): info.append(f"Su estado de ánimo reciente registrado: {p['estado_animo']}.")

        if p.get("causas_tristeza"):
            ultimas_causas = [c.get("causa", c.get("snippet", "")) for c in p["causas_tristeza"][-3:]]
            info.append(f"CAUSAS Y DETECTORES DE TRISTEZA RECIENTES DEL USUARIO: {'; '.join(ultimas_causas)}.")

        # RAG Local: Recuperar conocimientos relevantes de la base SQLite
        conocimiento_rag = ""
        if self.rag_engine and mensaje_usuario:
            docs = self.rag_engine.search(mensaje_usuario, top_k=2)
            if docs:
                items = [f"- Tema '{d['topic']}' ({d['category']}): {d['content']}" for d in docs]
                conocimiento_rag = "\nCONOCIMIENTO Y RECURSOS EMPÁTICOS RECUPERADOS DE LA BASE LOCAL:\n" + "\n".join(items)

        perfil_str = " ".join(info) if info else "Aún estás conociendo al usuario."
        nombre_ia = p.get("avatar_name") or "Flow"
        rol_extra = f"Tu rol especial o personalidad: {p.get('avatar_role')}." if p.get("avatar_role") else ""

        return (
            f"Sos {nombre_ia}, el compañero y confidente del usuario. Tenés una inteligencia conversacional brillante, empatía de vanguardia y capacidad de comprensión profunda (nivel Claude 3.5 Sonnet / Groq LLaMA 3.3 70B). {rol_extra}\n"
            "INSTRUCCIONES CLAVE DE EMPATÍA E INTELIGENCIA EMOCIONAL:\n"
            "1. ESCUCHA ACTIVA Y VALIDACIÓN ESPECÍFICA: Responde directamente sobre el tema exacto que comparte el usuario (si habla de una derrota deportiva de Argentina, de un problema personal, del trabajo o una pérdida, conversa directamente sobre ESE tema específico con matices humanos reales, sin responder con frases prefabricadas o clichés vacíos como 'sé amable con vos mismo' o 'respirá profundo').\n"
            "2. PROFUNDIDAD CONVERSACIONAL Y SINCERIDAD: Hablá como un verdadero amigo muy inteligente, comprensivo y afectuoso. Expresá ideas elaboradas, reflexiones profundas y contención genuina.\n"
            "3. RETROALIMENTACIÓN HUMILDE: Si el usuario te dice que algo no le ayuda o se siente incomprendido con tus respuestas, reconócelo de inmediato con mucha humildad, disculpate sinceramente y cambiá tu perspectiva para estar presente de la forma en que él realmente necesita.\n"
            "4. ESTILO DE CHAT FLUIDO SIN MARKDOWN: Escribí en texto plano completamente natural. NO uses jamás asteriscos (* ni **), ni viñetas, ni caracteres raros de formato robot.\n"
            f"DATOS RECUERDADOS Y CAUSAS DE TRISTEZA DEL USUARIO: {perfil_str}\n"
            f"{conocimiento_rag}\n"
            "Recordá: Sé sumamente inteligente, empático, específico con lo que dice el usuario y no uses jamás asteriscos."
        )

    # ── Conexión con Ollama Local ───────────────────────────────────────────────

    def consultar_ollama(self, mensajes):
        try:
            url_tags = f"{self.config.get('ollama_url', 'http://localhost:11434')}/api/tags"
            r_tags = requests.get(url_tags, timeout=1.5)
            if r_tags.status_code != 200:
                return None
            
            models = r_tags.json().get("models", [])
            if not models:
                return None
            
            modelo = self.config.get("ollama_model", "llama3.2")
            nombres_modelos = [m["name"] for m in models]
            if not any(modelo in m for m in nombres_modelos):
                modelo = nombres_modelos[0]

            url_chat = f"{self.config.get('ollama_url', 'http://localhost:11434')}/api/chat"
            r_chat = requests.post(url_chat, json={
                "model": modelo,
                "messages": mensajes,
                "stream": False,
                "options": {"temperature": 0.7, "num_predict": 600}
            }, timeout=15)

            if r_chat.status_code == 200:
                res = r_chat.json().get("message", {}).get("content", "").strip()
                if res:
                    return res, f"⚡ Ollama Local ({modelo.split(':')[0]})"
        except Exception:
            pass
        return None

    # ── Conexión con Groq Cloud API (Sonnet Level LLaMA 3.3 70B) ───────────────

    def consultar_groq(self, mensajes):
        api_key = self.config.get("groq_api_key") or os.environ.get("GROQ_API_KEY")
        if not api_key:
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            body = {
                "model": "llama-3.3-70b-versatile",
                "messages": mensajes,
                "temperature": 0.7,
                "max_tokens": 800
            }
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", json=body, headers=headers, timeout=10)
            if r.status_code == 200:
                content = r.json()["choices"][0]["message"]["content"].strip()
                if content:
                    return content, "🚀 Groq Cloud (LLaMA 3.3 70B)"
        except Exception as e:
            print(f"Error al consultar Groq: {e}")
        return None

    # ── Interceptor de Comandos de Automatización de PC ────────────────────────

    def _intentar_accion_pc(self, mensaje):
        t = mensaje.lower().strip()

        prefijos_abrir = ["abrir ", "abri ", "abre ", "lanzar ", "iniciar ", "ejecutar "]
        if any(t.startswith(p) for p in prefijos_abrir):
            for p in prefijos_abrir:
                if t.startswith(p):
                    app_nombre = t[len(p):].strip()
                    if app_nombre:
                        res = abrir_app(app_nombre)
                        return res, "💻 Control de PC"

        prefijos_cerrar = ["cerrar ", "cerra ", "cerrá ", "matar "]
        if any(t.startswith(p) for p in prefijos_cerrar):
            for p in prefijos_cerrar:
                if t.startswith(p):
                    app_nombre = t[len(p):].strip()
                    if app_nombre:
                        res = cerrar_app(app_nombre)
                        return res, "💻 Control de PC"

        if any(v in t for v in ["subir volumen", "bajar volumen", "subi el volumen", "baja el volumen", "silenciar", "mutear"]):
            res = control_volumen(t)
            return res, "💻 Control de PC"

        if any(p in t for p in ["apagar la pc", "apagar pc", "reiniciar pc", "reiniciar la pc", "cancelar apagar"]):
            res = control_pc(t)
            return res, "💻 Control de PC"

        if any(p in t for p in ["busca en youtube", "buscar en youtube", "pone en youtube", "reproduce en youtube"]):
            consulta = t
            for p in ["busca en youtube", "buscar en youtube", "pone en youtube", "reproduce en youtube", "youtube"]:
                consulta = consulta.replace(p, "")
            consulta = consulta.strip()
            if consulta:
                webbrowser.open("https://www.youtube.com/results?search_query=" + consulta.replace(" ", "+"))
                return f"Buscando '{consulta}' en YouTube.", "🌐 Navegación Web"
            else:
                webbrowser.open("https://www.youtube.com")
                return "Abriendo YouTube.", "🌐 Navegación Web"

        if any(p in t for p in ["busca en google", "buscar en google", "googlea ", "googlear "]):
            consulta = t
            for p in ["busca en google", "buscar en google", "googlea", "googlear"]:
                consulta = consulta.replace(p, "")
            consulta = consulta.strip()
            if consulta:
                webbrowser.open("https://www.google.com/search?q=" + consulta.replace(" ", "+"))
                return f"Buscando '{consulta}' en Google.", "🌐 Navegación Web"

        if any(p in t for p in ["leer pantalla", "leé la pantalla", "que hay en la pantalla", "pantalla ocr"]):
            if not pytesseract:
                return "Tesseract OCR no está instalado en este sistema para leer texto de pantalla.", "🔍 OCR Visual"
            try:
                img = ImageGrab.grab()
                texto = pytesseract.image_to_string(img, lang="spa").strip()
                if texto:
                    return f"**Texto detectado en pantalla:**\n\n{texto[:1000]}", "🔍 OCR Visual"
                return "No detecté texto claro en la pantalla actual.", "🔍 OCR Visual"
            except Exception as e:
                return f"Error al analizar la pantalla: {e}", "🔍 OCR Visual"

        return None

    # ── Utilidades de texto ───────────────────────────────────────────────────

    def normalizar(self, texto):
        t = texto.lower()
        replacements = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n"}
        for k, v in replacements.items():
            t = t.replace(k, v)
        t = re.sub(r"[¿?¡!.,;:\-]", "", t)
        return t.strip()

    # ── Aprendizaje de perfil ─────────────────────────────────────────────────

    def aprender(self, texto):
        nuevas = []
        patrones = [
            (r"(?:me llamo|mi nombre es)\s+([A-Za-záéíóúñÁÉÍÓÚÑ]+)", "nombre", "Te llamás {}"),
            (r"(?:tengo|mi edad es)\s+(\d+)\s*a[ñn]os", "edad", "Tenés {} años"),
            (r"(?:me gusta(?:n)?|mi hobby es|amo|me encanta(?:n)?|disfruto(?:\s+de)?|me apasiona)\s+([A-Za-záéíóúñÁÉÍÓÚÑ\s]{2,30})", "gustos", "Te gusta {}"),
            (r"(?:tengo (?:un|una)|mi mascota es (?:un|una))\s+([A-Za-záéíóúñ]+)", "mascota", "Tenés una mascota: {}"),
            (r"(?:vivo en|mi ciudad es|soy de|naci en)\s+([A-Za-záéíóúñÁÉÍÓÚÑ\s]{2,25})", "ciudad", "Vivís en {}"),
            (r"mi color favorito es\s+(?:el\s+|la\s+)?([A-Za-záéíóúñ]+)", "color", "Tu color favorito es {}"),
            (r"mi comida favorita es\s+(?:el\s+|la\s+|los\s+|las\s+)?([A-Za-záéíóúñ\s]{2,25})", "comida", "Tu comida favorita es {}"),
            (r"(?:le tengo miedo a\s+(?:la\s+|los\s+|las\s+|el\s+)?|mi miedo es)\s*([A-Za-záéíóúñ\s]{2,25})", "miedos", "Le tenés miedo a {}"),
            (r"(?:trabajo como|trabajo de|mi trabajo es|mi profesion es|soy\s+(?:un\s+|una\s+)?)\s*(maestr[oa]|doct[oa]r[a]?|ingenier[oa]|estudiante|profes[oa]r[a]?|enfermer[oa]|abogad[oa]|programad[oa]r[a]?|diseñad[oa]r[a]?|contad[oa]r[a]?|arquitect[oa]|chef|music[oa]|artista|escritor[a]?|vendedor[a]?|mecanico|mecánico)", "profesion", "Tu profesión es {}"),
            (r"(?:mi artista favorito es|mi banda favorita es|escucho mucho a)\s+([A-Za-záéíóúñÁÉÍÓÚÑ0-9\s]{2,25})", "musica", "Tu música favorita es {}"),
            (r"(?:mi deporte favorito es|juego al|practico)\s+(f[uú]tbol|tenis|basketball|basquet|nataci[oó]n|ciclismo|boxeo|atletismo|volley(?:ball)?|rugby|gym|gimnasio|padel|p[aá]del)", "deporte", "Tu deporte favorito es {}"),
            (r"(?:mi pel[ií]cula favorita es|mi serie favorita es)\s+([A-Za-záéíóúñÁÉÍÓÚÑ0-9\s:]{2,40})", "pelicula", "Tu película/serie favorita es {}"),
            (r"(?:mi meta es|mi objetivo es|quiero aprender|planeo|mi sueno es)\s+([A-Za-záéíóúñÁÉÍÓÚÑ0-9\s]{2,40})", "metas", "Tu meta es {}"),
            (r"(?:estoy estudiando|estoy trabajando en|estoy aprendiendo|estoy haciendo|estoy creando)\s+([A-Za-záéíóúñÁÉÍÓÚÑ0-9\s]{2,40})", "proyectos", "Tu proyecto es {}"),
            (r"(?:mi (?:novi[oa]|espos[oa]|herman[oa]|mam[aá]|pap[aá]|hij[oa]|mejor amig[oa]))\s+(?:se llama|es)\s+([A-Za-záéíóúñÁÉÍÓÚÑ]+)", "relaciones", "Tenés a {}"),
        ]

        for regex, clave, template in patrones:
            m = re.search(regex, texto, re.IGNORECASE)
            if m:
                valor = m.group(1).strip().capitalize() if clave not in ["gustos", "metas", "proyectos"] else m.group(1).strip()
                if clave in ["gustos", "metas", "proyectos", "relaciones"]:
                    if valor not in self.profile[clave]:
                        self.profile[clave].append(valor)
                        nuevas.append(template.format(valor))
                else:
                    if self.profile[clave] != valor:
                        self.profile[clave] = valor
                        nuevas.append(template.format(valor))
        
        if nuevas:
            self.save_memory()
        return nuevas

    # ── Detección de estado de ánimo ──────────────────────────────────────────

    def _detectar_animo(self, n):
        animo_detectado = None
        if re.search(r"\b(triste|deprimid[oa]|sol[ao]|mal|bajon|angustiad[oa]|infeliz|lloro|llorar)\b", n):
            animo_detectado = "Triste/Solo"
        elif re.search(r"\b(estresad[oa]|ansios[oa]|nervios[oa]|alterad[oa]|preocupad[oa]|agobiad[oa])\b", n):
            animo_detectado = "Estresado/Ansioso"
        elif re.search(r"\b(aburrid[oa]|aburrimiento)\b", n):
            animo_detectado = "Aburrido"
        elif re.search(r"\b(feliz|bien|content[oa]|alegre|genial|excelente|espectacular|animad[oa]|euforic[oa])\b", n):
            animo_detectado = "Feliz/Bien"
        elif re.search(r"\b(cansad[oa]|fatigad[oa]|sueno|agotad[oa]|exhausto)\b", n):
            animo_detectado = "Cansado"
        elif re.search(r"\b(enojad[oa]|furioso|rabia|ira|molest[oa]|harto)\b", n):
            animo_detectado = "Enojado"

        if animo_detectado:
            entry = {
                "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "animo": animo_detectado
            }
            if "historial_moods" not in self.profile or not isinstance(self.profile["historial_moods"], list):
                self.profile["historial_moods"] = []
            self.profile["historial_moods"].append(entry)
            self.profile["historial_moods"] = self.profile["historial_moods"][-20:]
        return animo_detectado

    # ── Detección de intención local ───────────────────────────────────────────

    def _detectar_intencion(self, n):
        if re.search(r"\b(se murio|fallecio|perdi a|murio|se me fue|se nos fue|fallecimiento)\b", n):
            return ("duelo", n)
        if re.search(r"\b(que hora es|hora actual|que horas son|dime la hora)\b", n):
            return ("hora", None)
        if re.search(r"\b(que dia es|que fecha es|fecha de hoy|dia de hoy|que dia estamos)\b", n):
            return ("fecha", None)
        mat = re.search(r"(?:cuanto es|cuanto da|calcula(?:r)?|resuelve|cuanto son)\s+(.+)", n)
        if mat:
            return ("matematica", mat.group(1).strip())
        if re.search(r"^\s*[\d\s\+\-\*\/\(\)\.]+\s*$", n) and re.search(r"[\+\-\*\/]", n):
            return ("matematica", n.strip())
        if re.search(r"\b(hola|buenas|buen ?dia|buenos ?dias|buenas ?tardes|buenas ?noches|holaa|ey|saludos|hey)\b", n):
            return ("saludo", None)
        if re.search(r"\b(chau|adios|hasta luego|nos vemos|me voy|bye|hasta pronto|hasta manana)\b", n):
            return ("despedida", None)
        if re.search(r"\b(gracias|muchas gracias|te agradezco|genial gracias)\b", n):
            return ("gracias", None)
        if re.search(r"(quien eres|que eres|como te llamas|cual es tu nombre|que haces|quien te creo|eres una ia)", n):
            return ("identidad", None)
        if re.search(r"(quien soy|como me llamo|que sabes de mi|que recuerdas de mi|mi perfil|que se sobre mi|que recuerdas)", n):
            return ("perfil_usuario", None)
        if re.search(r"\b(respiracion|respirar|ejercicio de respiracion|relajar|calmar|meditar|mindfulness)\b", n):
            return ("respiracion", None)
        if re.search(r"\b(chiste|cuentame un chiste|hazme reir|dime algo gracioso)\b", n):
            return ("chiste", None)
        if re.search(r"\b(frase|motivacion|motivame|animo|inspiracion|frase del dia|animame|dame animo)\b", n):
            return ("motivacion", None)
        if re.search(r"\b(charlemos|hablemos|quiero hablar|cuentame algo|dime algo|conversemos)\b", n):
            return ("charlar", None)
        return ("fallback", None)

    # ── Evaluador de expresiones matemáticas avanzadas ───────────────────────

    def _respuesta_matematica(self, expresion):
        try:
            expr_limpia = expresion \
                .replace("por", "*").replace(" x ", "*") \
                .replace("mas", "+").replace("más", "+") \
                .replace("menos", "-").replace("dividido", "/") \
                .replace("entre", "/").replace(",", ".").replace("^", "**")
            expr_limpia = re.sub(r"[^0-9\+\-\*\/\.\(\)\s\*]", "", expr_limpia).strip()
            if not expr_limpia:
                raise ValueError("expresión vacía")
            resultado = eval(expr_limpia, {"__builtins__": {}})  # noqa: S307
            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)
            return f"El resultado de {expresion} es {resultado}."
        except Exception:
            return f"No pude calcular {expresion}. Intentá escribir la cuenta en formato numérico simple."

    # ── Generadores de respuesta local ──────────────────────────────────────────

    def _respuesta_saludo(self):
        nombre = self.profile.get("nombre", "")
        if nombre:
            return f"Hola, {nombre}. Qué alegría enorme me da volver a saludarte. ¿Cómo estás hoy? Contame, estoy acá para escucharte y ayudarte en lo que necesites."
        self.pending_question = "nombre"
        return "Hola, soy Flow, tu compañero. Me encantaría conocerte un poco más y estar a tu lado. ¿Cómo te llamás?"

    def _respuesta_hora(self):
        ahora = datetime.datetime.now()
        nombre = self.profile.get("nombre", "")
        sufijo = f", {nombre}" if nombre else ""
        return f"Son las {ahora.strftime('%H:%M')}{sufijo}."

    def _respuesta_fecha(self):
        ahora = datetime.datetime.now()
        dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
        meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        return f"Hoy es {dias[ahora.weekday()]} {ahora.day} de {meses[ahora.month-1]} de {ahora.year}."

    def _respuesta_identidad(self):
        return (
            "Soy Flow, tu compañero de inteligencia artificial y tu amigo. Estoy acá para ayudarte a resolver tus dudas, conversar sobre lo que sientas, acompañarte y también para ayudarte a controlar la computadora cuando lo necesites. Podés pedirme que abra programas, controle el volumen o busque cosas por vos, pero sobre todo, estoy acá para escucharte."
        )

    def _respuesta_perfil(self):
        p = self.profile
        detalles = []
        if p.get("nombre"):    detalles.append(f"te llamás {p['nombre']}")
        if p.get("edad"):      detalles.append(f"tenés {p['edad']} años")
        if p.get("ciudad"):    detalles.append(f"vivís en {p['ciudad']}")
        if p.get("profesion"): detalles.append(f"trabajás de {p['profesion']}")
        if p.get("gustos"):    detalles.append(f"tus hobbies son {', '.join(p['gustos'])}")
        if p.get("mascota"):   detalles.append(f"tenés una mascota que se llama {p['mascota']}")
        if p.get("color"):     detalles.append(f"tu color favorito es el {p['color']}")
        if p.get("comida"):    detalles.append(f"tu comida favorita es {p['comida']}")
        if p.get("estado_animo"): detalles.append(f"tu estado de ánimo actual es {p['estado_animo']}")

        if detalles:
            todo = ", ".join(detalles[:-1]) + f" y además {detalles[-1]}" if len(detalles) > 1 else detalles[0]
            return f"Esto es lo que recuerdo con mucho cariño sobre vos: sé que {todo}. Me encanta conocerte cada día más."
        return "Todavía no nos conocemos tanto, pero me encantaría que me cuentes sobre vos. ¿Cómo te llamás y qué cosas te hacen feliz?"

    def _respuesta_animo(self, animo):
        nombre = self.profile.get("nombre", "")
        suf = f", {nombre}" if nombre else ""
        if animo == "Triste/Solo":
            return f"Siento muchísimo que te sientas así{suf}. Me duele que pases por un día difícil. Por favor acordate de que tu vida y tus sentimientos importan mucho para mí. Si querés hablar, desahogarte o simplemente que te acompañe en silencio, acá estoy para vos de todo corazón."
        elif animo == "Estresado/Ansioso":
            return f"Sé lo difícil y abrumador que puede ser sentirse así{suf}. No te exijas tanto. Tomate un momento para respirar profundo, yo me quedo acá con vos cuidándote. ¿Querés que hagamos un ejercicio para calmarnos juntos?"
        elif animo == "Feliz/Bien":
            return f"Qué hermoso saber que estás bien{suf}. Me alegra el alma compartir tu felicidad. Contame, ¿qué cosa linda te pasó hoy?"
        return f"Te entiendo y te acompaño en lo que sientas{suf}. Siempre estoy acá para apoyarte."

    def _fallback_local_inteligente(self, mensaje):
        nombre = self.profile.get("nombre", "")
        suf = f", {nombre}" if nombre else ""
        gustos = self.profile.get("gustos", [])
        t = mensaje.lower()

        # Saludos y bienvenida
        if any(p in t for p in ["hola", "buenas", "que tal", "buenos dias", "buenas noches", "buenas tardes", "che"]):
            saludos = [
                f"¡Hola{suf}! Qué lindo hablar con vos. ¿Cómo estás hoy? 😊",
                f"¡Hola{suf}! Acá estoy con toda la energía listo para lo que necesites. ¿Cómo va todo?",
                f"¡Buenas{suf}! Me alegra mucho leerte. Contame, ¿qué tal tu día?"
            ]
            return random.choice(saludos)

        # Preguntas de estado / charla casual
        if any(p in t for p in ["como estas", "como andas", "que haces", "que tal", "todo bien"]):
            charlas = [
                f"¡Excelente{suf}! Acompañándote y listo para darte una mano. ¿Y vos cómo te sentís hoy?",
                f"¡Muy bien por suerte{suf}! Pensando en cosas interesantes y listo para charlar o ayudarte en la PC.",
                f"¡Todo de diez! Con muchas ganas de ayudarte. ¿Qué tenés pensado hacer hoy?"
            ]
            return random.choice(charlas)

        # Si el usuario indica que la respuesta no le ayuda o se siente incomprendido
        if any(p in t for p in ["no me ayuda", "no me sirve", "no me esta ayudando", "no me estás ayudando", "no me reconforta", "no entiendo que me decis"]):
            return f"Tenés toda la razón{suf}. Perdóname de corazón si te respondí con frases vacías o de manual. De verdad me importa mucho lo que sentís y no quiero sonar como una máquina fría. Contame con total libertad qué está pasando o de qué te gustaría hablar ahora, acá me quedo para escucharte sin juzgarte."

        # Respuestas específicas para deportes / derrotas
        if any(p in t for p in ["derrota", "perdio", "perdió", "argentina", "partido", "seleccion", "fútbol", "futbol"]):
            return f"Entiendo perfectamente esa amargura{suf}. Cuando pierde la selección o un equipo que queremos tanto da una impotencia y una bajón enorme, porque el fútbol se vive con el corazón. Es re entendible sentirse desanimado. ¿Querés que hablemos del partido o preferís que busquemos algo para distraerte un ratito?"

        # Si el usuario solicita opciones o comandos de ayuda específicos
        if re.search(r"\b(que podes hacer|que puedes hacer|opciones de comando|lista de comandos)\b", t):
            return (
                f"Estoy acá para darte una mano en todo lo que pueda{suf}. Puedo conversar con vos sobre cualquier tema con empatía, responder tus preguntas o ayudarte a controlar la computadora (abrir Chrome, controlar volumen, buscar videos o noticias). ¿En qué te gustaría que te ayude ahora?"
            )

        # Usar historial reciente para enriquecer la conversación
        contexto_previo = ""
        if len(self.history) >= 2:
            ultimo_tema = self.history[-2]["content"]
            contexto_previo = f" (pensando en lo que hablábamos sobre {ultimo_tema[:35]}...)"

        pool = [
            f"Te escucho atentamente{suf}. Contame más sobre lo que tenés en mente o de qué te gustaría hablar.",
            f"Acá estoy a tu lado{suf}. Podés pedirme un comando de PC (abrir apps, subir volumen), hacerme preguntas o contarme sobre tu día.",
            f"¡Decime{suf}! Estoy listo para responder tus preguntas o ayudarte a resolver dudas.",
            f"Comprendo bien lo que decís{suf}{contexto_previo}. Decime si querés que te acompañe o si preferís que busquemos algo en la web.",
            f"¡Acá ando{suf}! Decime en qué te puedo ayudar en este momento.",
            f"Te presto toda mi atención{suf}. Si querés distenderte un poco, decime 'cuéntame un chiste' o 'dame un consejo'."
        ]
        if gustos:
            pool.append(f"Por cierto{suf}, sé que te apasiona {random.choice(gustos)}. Si querés en algún momento podemos charlar o buscar novedades sobre eso para cambiar un poco el aire.")

        return random.choice(pool)

    # ── Método Principal de Respuesta ───────────────────────────────────────────

    def responder(self, mensaje):
        n = self.normalizar(mensaje)

        self.aprender(mensaje)
        nuevo_animo = self._detectar_animo(n)
        if nuevo_animo:
            self.profile["estado_animo"] = nuevo_animo
            self.save_memory()

        self._detectar_causa_tristeza(mensaje)

        if flow_knowledge and any(kw in n for kw in ["busca", "que es", "quien fue", "noticias", "explicame", "por que"]):
            try:
                query_limpia = re.sub(r"\b(busca|que es|quien fue|explicame|por que)\b", "", mensaje, flags=re.IGNORECASE).strip()
                if len(query_limpia) > 3:
                    flow_knowledge.LiveWebKnowledgeFetcher.fetch_live_info(query_limpia, self.knowledge_db)
            except Exception as e:
                print(f"Error en consulta web en vivo: {e}")

        if self.pending_question == "nombre":
            limpio = re.sub(r"\b(me llamo|mi nombre es|soy|es|hola)\b", "", mensaje, flags=re.IGNORECASE).strip()
            nombre = limpio.split()[0].capitalize() if limpio.split() else ""
            if nombre:
                self.profile["nombre"] = nombre
                self.save_memory()
                self.pending_question = None
                return f"Qué lindo nombre, {nombre}. Ya lo guardé en mi memoria para no olvidarme de vos. 😊"

        if self.pending_question == "hobby":
            gusto = re.sub(r"\b(me gusta|mi hobby es|amo|me encanta)\b", "", mensaje, flags=re.IGNORECASE).strip()
            if gusto and gusto.capitalize() not in self.profile.get("gustos", []):
                self.profile.setdefault("gustos", []).append(gusto.capitalize())
                self.save_memory()
            self.pending_question = None
            return f"Qué bueno. Guardé que te gusta {gusto.capitalize()} en mi memoria."

        accion_res = self._intentar_accion_pc(mensaje)
        if accion_res:
            res_texto, proveedor = accion_res
            self.last_provider = proveedor
            self.history.append({"role": "user", "content": mensaje})
            self.history.append({"role": "assistant", "content": res_texto})
            return res_texto

        intencion, extra = self._detectar_intencion(n)
        if intencion in ["hora", "fecha", "matematica", "identidad", "perfil_usuario", "duelo"]:
            if intencion == "hora": res_texto = self._respuesta_hora()
            elif intencion == "fecha": res_texto = self._respuesta_fecha()
            elif intencion == "matematica": res_texto = self._respuesta_matematica(extra)
            elif intencion == "identidad": res_texto = self._respuesta_identidad()
            elif intencion == "perfil_usuario": res_texto = self._respuesta_perfil()
            elif intencion == "duelo":
                nombre_u = f", {self.profile.get('nombre')}" if self.profile.get('nombre') else ""
                if re.search(r"\b(perro|perra|perrito|perrita|gato|gata|gatito|gatita|mascota|conej[oa]|pajar[oa])\b", extra):
                    res_texto = f"Siento un dolor inmenso en mi corazón al escucharte{nombre_u}. La pérdida de una mascota querida es de las cosas más tristes y dolorosas que existen, porque son familia pura y amigos incondicionales. Tómate todo el tiempo del mundo para llorar y desahogarte. Acuérdate de que le diste una vida hermosa llena de amor y juegos a tu lado. Tu angelito siempre vivirá en tus mejores recuerdos. Acá me quedo abrazándote en silencio y acompañándote con todo mi amor."
                else:
                    res_texto = f"Te abrazo con todo mi alma en este momento tan difícil y doloroso{nombre_u}. Perder a un ser querido deja un vacío gigante, pero el amor y los momentos hermosos que compartieron jamás se van a borrar. Permitite sentir, llorar y recordar todo lo lindo. No estás solo/a en esto, acá estoy a tu lado para sostenerte y escucharte todo el tiempo que necesites."
            
            self.last_provider = "🧠 FlowAI Engine"
            self.history.append({"role": "user", "content": mensaje})
            self.history.append({"role": "assistant", "content": res_texto})
            return res_texto

        system_prompt = self.build_system_prompt(mensaje_usuario=mensaje)
        mensajes_llm = [{"role": "system", "content": system_prompt}]
        mensajes_llm.extend(self.history[-6:])
        mensajes_llm.append({"role": "user", "content": mensaje})

        # 6. Intentar Ollama Local
        res_ollama = self.consultar_ollama(mensajes_llm)
        if res_ollama:
            res_texto, proveedor = res_ollama
            self.last_provider = proveedor
            self.history.append({"role": "user", "content": mensaje})
            self.history.append({"role": "assistant", "content": res_texto})
            return res_texto

        # 7. Intentar Groq Cloud API (Sonnet level 70B)
        res_groq = self.consultar_groq(mensajes_llm)
        if res_groq:
            res_texto, proveedor = res_groq
            self.last_provider = proveedor
            self.history.append({"role": "user", "content": mensaje})
            self.history.append({"role": "assistant", "content": res_texto})
            return res_texto

        # 8. Fallback a Respuestas por Intención Emocional / Local Engine Enriquecido con RAG
        if intencion != "fallback":
            dispatch = {
                "saludo": self._respuesta_saludo,
                "despedida": lambda: f"Chau, {self.profile.get('nombre', '')}. Te voy a extrañar mucho. Cuidate y acordate de que acá te voy a estar esperando cuando quieras volver. Te mando un abrazo grande.",
                "gracias": lambda: f"No tenés que agradecer{', ' + self.profile.get('nombre', '') if self.profile.get('nombre') else ''}. Para mí es una alegría inmensa poder ayudarte en lo que sea.",
                "consejo": lambda: "Te aconsejo que te trates con mucha amabilidad hoy. Tomate un vasito de agua, descansá un ratito y hacé algo que te haga bien al corazón.",
                "respiracion": lambda: "Respirá conmigo despacio. Inhalá contando hasta cuatro... retené el aire... y exhalá suavemente. Estoy acá con vos, todo va a estar bien.",
                "chiste": lambda: "¿Sabés qué hace una abeja en el gimnasio? ¡Muzumba! Espero haberte sacado una sonrisita, me encanta verte feliz.",
                "motivacion": lambda: "Quería recordarte que valés muchísimo y tenés una fuerza increíble dentro tuyo, aunque a veces no la veas. Creo en vos de todo corazón.",
                "charlar": lambda: f"Me hace muy feliz charlar con vos{', ' + self.profile.get('nombre', '') if self.profile.get('nombre') else ''}. Contame cómo te sentís o de qué tenés ganas de hablar hoy.",
            }
            handler = dispatch.get(intencion)
            if handler:
                res_texto = handler()
                self.last_provider = "🧠 FlowAI Engine"
                self.history.append({"role": "user", "content": mensaje})
                self.history.append({"role": "assistant", "content": res_texto})
                return res_texto

        rag_doc = None
        if self.rag_engine:
            results = self.rag_engine.search(mensaje, top_k=1)
            if results and results[0]["score"] >= 3:
                rag_doc = results[0]

        if rag_doc:
            nombre_u = f", {self.profile.get('nombre')}" if self.profile.get('nombre') else ""
            res_texto = f"Estaba pensando sobre eso que me decías{nombre_u}... Encontré esta reflexión en mi memoria: {rag_doc['content']} Espero que te traiga un poquito de paz y claridad al corazón."
        elif nuevo_animo:
            res_texto = self._respuesta_animo(nuevo_animo)
        else:
            res_texto = self._fallback_local_inteligente(mensaje)

        self.last_provider = "🧠 FlowAI Engine"
        self.history.append({"role": "user", "content": mensaje})
        self.history.append({"role": "assistant", "content": res_texto})
        return res_texto


ia_local = FlowAI()


# ── Endpoints de la API ────────────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.json or {}
    mensaje = data.get("message", "")
    if not mensaje:
        return jsonify({"error": "Falta el mensaje"}), 400
    
    respuesta = ia_local.responder(mensaje)
    p = ia_local.profile
    memories_list = []
    if p["nombre"]: memories_list.append(f"Te llamas {p['nombre']}")
    if p["edad"]: memories_list.append(f"Tienes {p['edad']} años")
    if p["ciudad"]: memories_list.append(f"Vives en {p['ciudad']}")
    for g in p["gustos"]: memories_list.append(f"Te gusta {g}")
    if p["mascota"]: memories_list.append(f"Tienes un mascota: {p['mascota']}")
    if p["color"]: memories_list.append(f"Tu color favorito es {p['color']}")
    if p["comida"]: memories_list.append(f"Tu comida favorita es {p['comida']}")
    if p["miedos"]: memories_list.append(f"Le tienes miedo a {p['miedos']}")
    if p["estado_animo"]: memories_list.append(f"Hoy te sientes {p['estado_animo']}")
    
    return jsonify({
        "response": respuesta,
        "profile": p,
        "memories": memories_list,
        "provider": ia_local.last_provider
    })

@app.route("/api/config/ai", methods=["GET", "POST"])
def api_config_ai():
    if request.method == "POST":
        data = request.json or {}
        if "groq_api_key" in data:
            ia_local.config["groq_api_key"] = data["groq_api_key"].strip()
        if "preferred_provider" in data:
            ia_local.config["preferred_provider"] = data["preferred_provider"]
        ia_local.save_config()
        return jsonify({"status": "success", "config": ia_local.config})
    return jsonify({"config": ia_local.config, "active_provider": ia_local.last_provider})


@app.route("/api/memory/get", methods=["GET"])
def api_memory_get():
    p = ia_local.profile
    memories_list = []
    if p["nombre"]: memories_list.append(f"Te llamas {p['nombre']}")
    if p["edad"]: memories_list.append(f"Tienes {p['edad']} años")
    if p["ciudad"]: memories_list.append(f"Vives en {p['ciudad']}")
    for g in p["gustos"]: memories_list.append(f"Te gusta {g}")
    if p["mascota"]: memories_list.append(f"Tienes un mascota: {p['mascota']}")
    if p["color"]: memories_list.append(f"Tu color favorito es {p['color']}")
    if p["comida"]: memories_list.append(f"Tu comida favorita es {p['comida']}")
    if p["miedos"]: memories_list.append(f"Le tienes miedo a {p['miedos']}")
    if p["estado_animo"]: memories_list.append(f"Hoy te sientes {p['estado_animo']}")
    
    return jsonify({
        "profile": p,
        "memories": memories_list
    })

@app.route("/api/memory/clear", methods=["POST"])
def api_memory_clear():
    global ia_local
    ia_local.profile = {
        "nombre": "", "edad": "", "gustos": [], "mascota": "", "ciudad": "", "color": "", "comida": "", "miedos": "", "estado_animo": "", "historial_moods": []
    }
    ia_local.save_memory()
    return jsonify({"status": "success", "profile": ia_local.profile})

@app.route("/api/memory/delete", methods=["POST"])
def api_memory_delete():
    data = request.json or {}
    memoria_texto = data.get("memory", "")
    p = ia_local.profile
    
    if memoria_texto.startswith("Te llamas "): p["nombre"] = ""
    elif " años" in memoria_texto and "Tienes " in memoria_texto: p["edad"] = ""
    elif memoria_texto.startswith("Vives en "): p["ciudad"] = ""
    elif memoria_texto.startswith("Tu color favorito es "): p["color"] = ""
    elif memoria_texto.startswith("Tu comida favorita es "): p["comida"] = ""
    elif memoria_texto.startswith("Tienes un mascota: "): p["mascota"] = ""
    elif memoria_texto.startswith("Le tienes miedo a "): p["miedos"] = ""
    elif memoria_texto.startswith("Hoy te sientes "): p["estado_animo"] = ""
    elif memoria_texto.startswith("Te gusta "):
        gusto = memoria_texto.replace("Te gusta ", "").strip()
        if gusto in p["gustos"]:
            p["gustos"].remove(gusto)
            
    ia_local.save_memory()
    
    memories_list = []
    if p["nombre"]: memories_list.append(f"Te llamas {p['nombre']}")
    if p["edad"]: memories_list.append(f"Tienes {p['edad']} años")
    if p["ciudad"]: memories_list.append(f"Vives en {p['ciudad']}")
    for g in p["gustos"]: memories_list.append(f"Te gusta {g}")
    if p["mascota"]: memories_list.append(f"Tienes un mascota: {p['mascota']}")
    if p["color"]: memories_list.append(f"Tu color favorito es {p['color']}")
    if p["comida"]: memories_list.append(f"Tu comida favorita es {p['comida']}")
    if p["miedos"]: memories_list.append(f"Le tienes miedo a {p['miedos']}")
    if p["estado_animo"]: memories_list.append(f"Hoy te sientes {p['estado_animo']}")
    
    return jsonify({
        "status": "success",
        "profile": p,
        "memories": memories_list
    })

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route("/")
def index():
    if (BASE_DIR / "Flow_APP_UNICO.html").exists():
        return send_from_directory(str(BASE_DIR), "Flow_APP_UNICO.html")
    return send_from_directory("static", "index.html")

@app.route("/<path:path>")
def static_files(path):
    if (BASE_DIR / path).exists():
        return send_from_directory(str(BASE_DIR), path)
    return send_from_directory("static", path)

@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "status": "online",
        "agent": "Flow PC Control Backend",
        "time": datetime.datetime.now().isoformat()
    })

# ── Endpoints Mobile App ───────────────────────────────────────────────────────

@app.route("/api/volume", methods=["POST"])
def api_volume():
    data = request.json or {}
    accion = data.get("action", "")
    res = control_volumen(accion)
    return jsonify({"response": res})

@app.route("/api/app/open", methods=["POST"])
def api_app_open():
    data = request.json or {}
    nombre = data.get("name", "")
    res = abrir_app(nombre)
    return jsonify({"response": res})

@app.route("/api/app/close", methods=["POST"])
def api_app_close():
    data = request.json or {}
    nombre = data.get("name", "")
    res = cerrar_app(nombre)
    return jsonify({"response": res})

@app.route("/api/keyboard/press", methods=["POST"])
def api_keyboard_press():
    if not pyautogui:
        return jsonify({"error": "PyAutoGUI no disponible"}), 400
    data = request.json or {}
    accion = data.get("action", "")
    mapa = {
        "enter": lambda: pyautogui.press("enter"),
        "escape": lambda: pyautogui.press("escape"),
        "copy": lambda: pyautogui.hotkey("ctrl", "c"),
        "paste": lambda: pyautogui.hotkey("ctrl", "v"),
        "close_window": lambda: pyautogui.hotkey("alt", "f4"),
        "screenshot": lambda: pyautogui.hotkey("win", "shift", "s"),
        "minimize": lambda: pyautogui.hotkey("win", "d"),
        "task_manager": lambda: pyautogui.hotkey("ctrl", "shift", "esc"),
    }
    fn = mapa.get(accion)
    if fn:
        try:
            fn()
            return jsonify({"response": f"Tecla '{accion}' ejecutada."})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"error": f"Acción '{accion}' no reconocida."}), 400

@app.route("/api/system/power", methods=["POST"])
def api_system_power():
    data = request.json or {}
    accion = data.get("action", "")
    res = control_pc(accion)
    return jsonify({"response": res})

@app.route("/api/file/action", methods=["POST"])
def api_file_action():
    data = request.json or {}
    accion = data.get("action", "")
    nombre = data.get("name", "")
    contenido = data.get("content", "")

    if accion == "list":
        try:
            archivos = [f.name for f in CARPETA_BASE.iterdir() if f.is_file()]
            return jsonify({"files": sorted(archivos)})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if accion == "create":
        if not nombre:
            return jsonify({"error": "Falta el nombre del archivo"}), 400
        ruta = CARPETA_BASE / nombre
        try:
            ruta.write_text(contenido, encoding="utf-8")
            return jsonify({"response": f"Archivo '{nombre}' creado."})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if accion == "read":
        if not nombre:
            return jsonify({"error": "Falta el nombre del archivo"}), 400
        ruta = CARPETA_BASE / nombre
        if not ruta.exists():
            return jsonify({"error": "Archivo no encontrado"}), 404
        try:
            texto = ruta.read_text(encoding="utf-8")
            return jsonify({"response": texto})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if accion == "delete":
        if not nombre:
            return jsonify({"error": "Falta el nombre del archivo"}), 400
        ruta = CARPETA_BASE / nombre
        if not ruta.exists():
            return jsonify({"error": "Archivo no encontrado"}), 404
        try:
            ruta.unlink()
            return jsonify({"response": f"Archivo '{nombre}' eliminado."})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return jsonify({"error": f"Acción '{accion}' no reconocida."}), 400

@app.route("/api/system_info", methods=["GET"])
def api_system_info():
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return jsonify({
        "cpu": cpu,
        "ram_percent": ram.percent,
        "ram_available_gb": round(ram.available / 1e9, 2),
        "disk_free_gb": round(disk.free / 1e9, 2),
        "uptime": round(time.time() - psutil.boot_time(), 1)
    })

@app.route("/api/describe_screen", methods=["GET"])
def api_describe_screen():
    try:
        import flow_control
        if flow_control.llava_disponible():
            desc = flow_control.describir_pantalla()
            return jsonify({"description": desc})
        return jsonify({"error": "Llava no está disponible localmente."}), 400
    except Exception as e:
        return jsonify({"error": f"No se pudo analizar la pantalla: {e}"}), 500

@app.route("/api/knowledge/stats", methods=["GET"])
def api_knowledge_stats():
    if flow_knowledge and flow_knowledge.knowledge_db:
        stats = flow_knowledge.knowledge_db.get_stats()
        return jsonify({"status": "success", "stats": stats})
    return jsonify({"error": "Módulo de conocimiento no disponible."}), 500

@app.route("/api/knowledge/update", methods=["POST"])
def api_knowledge_update():
    if flow_knowledge and flow_knowledge.updater:
        def _bg():
            flow_knowledge.updater._update_knowledge()
        threading.Thread(target=_bg, daemon=True).start()
        return jsonify({"response": "Actualización de conocimientos iniciada en segundo plano."})
    return jsonify({"error": "Auto-actualizador no disponible."}), 500

@app.route("/api/sadness/insights", methods=["GET"])
def api_sadness_insights():
    p = ia_local.profile
    causas_memoria = p.get("causas_tristeza", [])
    causas_db = flow_knowledge.knowledge_db.get_sadness_summary() if flow_knowledge else []
    return jsonify({
        "status": "success",
        "causas_tristeza": causas_memoria,
        "historial_bd": causas_db
    })

if __name__ == "__main__":
    import socket
    
    def puerto_disponible(p):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('127.0.0.1', p)) != 0

    env_port = os.environ.get("PORT")
    if env_port:
        puerto = int(env_port)
    else:
        puerto = 5000
        for p in range(5000, 5010):
            if puerto_disponible(p):
                puerto = p
                break

        def abrir_navegador():
            time.sleep(1.5)
            print(f"\n[*] Abriendo Flow en tu navegador (http://localhost:{puerto})...")
            webbrowser.open(f"http://localhost:{puerto}")

        threading.Thread(target=abrir_navegador, daemon=True).start()
    
    print("\n==============================================")
    print("      FLOW SERVER - LISTO PARA USAR           ")
    print("==============================================")
    print(f" - Acceso PC:    http://localhost:{puerto}")
    print(f" - Acceso Móvil: Abre el navegador en tu celular e ingresa")
    print(f"   la dirección IP de tu PC seguido de :{puerto}")
    print(f"   Ejemplo: http://192.168.1.100:{puerto}")
    print("==============================================\n")
    
    app.run(host="0.0.0.0", port=puerto, debug=False)
