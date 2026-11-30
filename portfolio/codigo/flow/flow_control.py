"""
flow_control.py — Motor de control de PC para Flow
Combina:
  - Visión con llava (Ollama) para entender la pantalla
  - UIA (uiautomation) para interactuar con elementos reales de Windows
  - pyautogui para mouse y teclado
  - pywinauto para control de ventanas
"""
import threading
import subprocess
import pathlib
import time
import base64
import io
import os
import requests
import pyautogui
import uiautomation as auto
from PIL import ImageGrab

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.3

OLLAMA_URL_CHAT   = "http://localhost:11434/api/chat"
OLLAMA_URL_VISION = "http://localhost:11434/api/generate"
MODELO_TEXTO      = "llama3.2"
MODELO_VISION     = "llava"

# ── Captura de pantalla ────────────────────────────────────────────────────────
def capturar_pantalla_b64():
    img = ImageGrab.grab()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()

def describir_pantalla():
    """Usa llava para describir qué hay en pantalla."""
    try:
        img_b64 = capturar_pantalla_b64()
        r = requests.post(OLLAMA_URL_VISION, json={
            "model": MODELO_VISION,
            "prompt": (
                "Describe en español qué hay en esta pantalla de computadora. "
                "Menciona: el programa abierto, botones visibles, texto importante, "
                "campos de entrada y cualquier elemento interactivo. Sé conciso."
            ),
            "images": [img_b64],
            "stream": False,
        }, timeout=30)
        return r.json().get("response", "").strip()
    except Exception as e:
        return f"No pude analizar la pantalla: {e}"

def llava_disponible():
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        return any("llava" in m["name"] for m in r.json().get("models", []))
    except Exception:
        return False

# ── Planificador de acciones con IA ───────────────────────────────────────────
SYSTEM_AGENTE = """Sos un agente de control de computadora. 
Tu trabajo es convertir instrucciones del usuario en una lista de pasos concretos.
Cada paso debe ser en este formato exacto (uno por línea):
CLICK:texto_del_boton_o_elemento
ESCRIBIR:texto_a_escribir
TECLA:nombre_tecla (enter, tab, escape, ctrl+c, ctrl+v, alt+f4, win, etc)
ESPERAR:segundos
ABRIR:nombre_aplicacion
WEB:url
SCROLL:arriba o abajo
SCREENSHOT:descripcion_de_lo_que_busco

Solo respondé con los pasos, sin explicaciones ni texto adicional.
Ejemplos:
Usuario: abrí el bloc de notas y escribí hola mundo
ABRIR:notepad
ESPERAR:1
ESCRIBIR:hola mundo

Usuario: buscá en google recetas de pizza
WEB:https://www.google.com/search?q=recetas+de+pizza

Usuario: cerrá la ventana actual
TECLA:alt+f4
"""

def planificar_acciones(instruccion, contexto_pantalla=""):
    """Usa llama3.2 para convertir una instrucción en pasos concretos."""
    try:
        mensajes = [
            {"role": "system", "content": SYSTEM_AGENTE},
        ]
        if contexto_pantalla:
            mensajes.append({"role": "user", "content": f"Pantalla actual: {contexto_pantalla}"})
        mensajes.append({"role": "user", "content": instruccion})

        r = requests.post(OLLAMA_URL_CHAT, json={
            "model": MODELO_TEXTO,
            "messages": mensajes,
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 200}
        }, timeout=30)
        return r.json()["message"]["content"].strip()
    except Exception as e:
        return f"ERROR:{e}"

# ── Ejecutor de pasos ──────────────────────────────────────────────────────────
def encontrar_elemento_uia(texto):
    """Busca un elemento en la pantalla por texto usando UIA."""
    try:
        # Buscar en toda la pantalla
        for ctrl_type in [auto.ButtonControl, auto.EditControl, auto.MenuItemControl,
                          auto.ListItemControl, auto.HyperlinkControl, auto.TextControl]:
            try:
                elem = ctrl_type(searchDepth=8, Name=texto)
                if elem.Exists(0.5):
                    return elem
            except Exception:
                pass
        # Búsqueda parcial
        desktop = auto.GetRootControl()
        for elem in desktop.GetChildren():
            try:
                found = elem.Control(searchDepth=6, Name=texto)
                if found.Exists(0.3):
                    return found
            except Exception:
                pass
    except Exception:
        pass
    return None

def click_elemento(texto):
    """Hace clic en un elemento por su texto."""
    elem = encontrar_elemento_uia(texto)
    if elem:
        try:
            elem.Click()
            return True
        except Exception:
            pass
    # Fallback: buscar con pyautogui
    try:
        pos = pyautogui.locateOnScreen(texto, confidence=0.7)
        if pos:
            pyautogui.click(pos)
            return True
    except Exception:
        pass
    return False

def ejecutar_pasos(pasos_texto, callback_hablar):
    """Ejecuta una lista de pasos uno por uno."""
    pasos = [p.strip() for p in pasos_texto.strip().split("\n") if p.strip() and ":" in p]

    for paso in pasos:
        tipo, _, valor = paso.partition(":")
        tipo = tipo.strip().upper()
        valor = valor.strip()

        try:
            if tipo == "ABRIR":
                subprocess.Popen(valor, shell=True)
                time.sleep(1.5)

            elif tipo == "WEB":
                import webbrowser
                if not valor.startswith("http"):
                    valor = "https://" + valor
                webbrowser.open(valor)
                time.sleep(1)

            elif tipo == "CLICK":
                if not click_elemento(valor):
                    # Intentar con pyautogui buscando texto en pantalla
                    callback_hablar(f"Buscando {valor} en pantalla.")
                    time.sleep(0.5)

            elif tipo == "ESCRIBIR":
                pyautogui.write(valor, interval=0.05)
                time.sleep(0.3)

            elif tipo == "TECLA":
                keys = valor.lower().replace("+", " ").split()
                if len(keys) == 1:
                    pyautogui.press(keys[0])
                else:
                    pyautogui.hotkey(*keys)
                time.sleep(0.3)

            elif tipo == "ESPERAR":
                try:
                    time.sleep(float(valor))
                except Exception:
                    time.sleep(1)

            elif tipo == "SCROLL":
                if "arriba" in valor:
                    pyautogui.scroll(5)
                else:
                    pyautogui.scroll(-5)

            elif tipo == "SCREENSHOT":
                if llava_disponible():
                    desc = describir_pantalla()
                    callback_hablar(f"En pantalla veo: {desc[:300]}")

        except Exception as e:
            print(f"Error en paso {paso}: {e}")

# ── Función principal ──────────────────────────────────────────────────────────
def ejecutar_tarea(instruccion, callback_hablar, callback_fin):
    """
    Punto de entrada principal.
    Analiza la instrucción, planifica los pasos y los ejecuta.
    """
    def _run():
        try:
            callback_hablar("Analizando la tarea.")

            # Si llava está disponible, capturar contexto de pantalla
            contexto = ""
            if llava_disponible():
                contexto = describir_pantalla()

            # Planificar pasos
            pasos = planificar_acciones(instruccion, contexto)

            if pasos.startswith("ERROR"):
                callback_hablar("No pude planificar la tarea. Intentá de nuevo.")
                callback_fin()
                return

            # Ejecutar
            ejecutar_pasos(pasos, callback_hablar)
            callback_fin()

        except Exception as e:
            callback_hablar(f"Ocurrió un error al ejecutar la tarea.")
            print(f"Error ejecutar_tarea: {e}")
            callback_fin()

    threading.Thread(target=_run, daemon=True).start()
