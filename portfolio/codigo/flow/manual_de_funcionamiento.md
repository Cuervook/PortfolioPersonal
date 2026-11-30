# 📘 Manual Completo de Funcionamiento - Flow AI

Este documento explica en detalle el funcionamiento técnico y operativo de **Flow AI**, un asistente virtual e inteligencia artificial híbrida para control de computadora y apoyo personal.

---

## 📑 Tabla de Contenidos
1. [Visión General y Arquitectura](#1-visión-general-y-arquitectura)
2. [Estructura de Archivos del Proyecto](#2-estructura-de-archivos-del-proyecto)
3. [Cómo Iniciar el Programa](#3-cómo-iniciar-el-programa)
4. [El Motor de IA Híbrido (FlowAI 2.0)](#4-el-motor-de-ia-híbrido-flowai-20)
5. [Control de Computadora y Funcionalidades](#5-control-de-computadora-y-funcionalidades)
6. [Interfaz Web y Aplicación PWA](#6-interfaz-web-y-aplicación-pwa)
7. [Preguntas Frecuentes y Solución de Problemas](#7-preguntas-frecuentes-y-solución-de-problemas)

---

## 1. 🌟 Visión General y Arquitectura

**Flow** es un servidor local y aplicación web progresiva (PWA) que combina:
- **Inteligencia Artificial Multinivel**: Funciona sin internet (offline) mediante algoritmos propios u Ollama local, y opcionalmente se conecta a servicios ultrarrápidos en la nube (Groq Cloud API).
- **Control de Escritorio Windows**: Permite abrir/cerrar aplicaciones, controlar el volumen del sistema, buscar contenidos, descargar videos, leer el texto de la pantalla (OCR) y programar el apagado del equipo.
- **Memoria y Perfil Persistente**: Aprende automáticamente datos sobre el usuario (nombre, gustos, ciudad, estado de ánimo) y los utiliza para ofrecer respuestas empáticas e hiper-personalizadas.

```
┌───────────────────────────────────────────────────────────────────────────┐
│                           INTERFAZ WEB / PWA                              │
│                (Navegador PC o Celular http://localhost:5000)             │
└─────────────────────────────────────┬─────────────────────────────────────┘
                                      │ Solicitudes HTTP (REST API)
                                      ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                      SERVIDOR BACKEND (Flask / Python)                    │
│                                (ayudante.py)                              │
├─────────────────────────────────────┬─────────────────────────────────────┤
│   A. Control de Automatización PC   │    B. Motor Híbrido FlowAI 2.0      │
│   (pyautogui, uiautomation, OCR)    │    (Ollama / Groq / Engine Local)   │
└─────────────────────────────────────┴─────────────────────────────────────┘
```

---

## 2. 📁 Estructura de Archivos del Proyecto

| Archivo / Carpeta | Descripción |
| :--- | :--- |
| **`iniciar.bat`** | Script ejecutable para Windows. Detecta Python, instala dependencias automáticamente y lanza el servidor. |
| **`Flow.bat`** | Acceso directo de inicio rápido que invoca a `iniciar.py` / `iniciar.bat`. |
| **`iniciar.py`** | Script Python auxiliar para verificar codificación de líneas CRLF y arrancar el servidor. |
| **`ayudante.py`** | **Servidor Backend Principal (Flask)**. Contiene el motor `FlowAI`, endpoints REST, automatización y manejo de archivos. |
| **`flow_control.py`** | Módulo de interacción avanzada con Windows (UIA, PyAutoGUI, captura de pantalla e integración Ollama/Llava). |
| **`requirements.txt`** | Lista de dependencias Python requeridas (Flask, PyAutoGUI, Pillow, psutil, requests, edge-tts, etc.). |
| **`static/`** | Carpeta que contiene la interfaz web (`index.html`), manifiesto PWA (`manifest.json`) e íconos. |
| **`flow_memory.json`** | Base de datos JSON donde la IA guarda la memoria y perfil del usuario de forma 100% local. |
| **`flow_config.json`** | Archivo donde se guardan las configuraciones de IA (API Keys, modelos y opciones). |

---

## 3. 🚀 Cómo Iniciar el Programa

### En tu computadora o en cualquier otra PC:
1. Haz doble clic en **`iniciar.bat`** o **`Flow.bat`**.
2. El script realizará de forma automática los siguientes pasos:
   - **Verificación de Python**: Comprueba si `python` o `py` están instalados. Si no lo están, **descarga e instala Python 3.11 de forma silenciosa**.
   - **Instalación de Dependencias**: Ejecuta `pip install -r requirements.txt` para instalar las librerías necesarias.
   - **Verificación de Tesseract OCR**: Comprueba si el lector de texto de pantalla está presente.
   - **Asignación de Puerto**: Intenta abrir el puerto `5000`. Si está ocupado, selecciona automáticamente el `5001`, `5002`, etc.
   - **Apertura del Navegador**: Abre automáticamente `http://localhost:5000` en tu navegador web predeterminado.

### Acceso desde el Celular (Móvil):
1. Asegúrate de que el celular esté conectado a la misma red Wi-Fi que la PC.
2. Abre el navegador de tu celular e ingresa la **Dirección IP de tu PC** seguida del puerto (ejemplo: `http://192.168.1.100:5000`).

---

## 4. 🧠 El Motor de IA Híbrido (FlowAI 2.0)

Cuando le envías un mensaje a Flow, la IA procesa la solicitud siguiendo esta **jerarquía de 5 niveles**:

```
                          Mensaje del Usuario
                                   │
                                   ▼
                    [ 1. ¿Es comando de PC/Navegación? ]
                                   │
                   ┌───────────────┴───────────────┐
                  Sí                               No
                   │                               │
       [ Ejecutar Acción PC ]                      ▼
                                     [ 2. ¿Consulta Local Inmediata? ]
                                     (Hora, Fecha, Matemáticas, Perfil)
                                                   │
                                   ┌───────────────┴───────────────┐
                                  Sí                               No
                                   │                               │
                        [ Responder Localmente ]                   ▼
                                                      [ 3. ¿Ollama Local Activo? ]
                                                      (http://localhost:11434)
                                                                   │
                                                   ┌───────────────┴───────────────┐
                                                  Sí                               No
                                                   │                               │
                                        [ Usar LLaMA 3.2 Local ]                   ▼
                                                                     [ 4. ¿Groq API Configurada? ]
                                                                                   │
                                                                   ┌───────────────┴───────────────┐
                                                                  Sí                               No
                                                                   │                               │
                                                        [ Usar Groq Cloud 70B ]                    ▼
                                                                                   [ 5. Engine Local 2.0 ]
                                                                                   (Fallback inteligente)
```

### Características Principales de la IA:
- **Memoria Continua (Multiturno)**: Retiene las últimas interacciones de la conversación para responder preguntas de seguimiento (*"¿Qué estábamos hablando?"*, *"Calcula eso por dos"*).
- **Personalización Empática**: Toda la información de tu perfil guardado se inyecta en el prompt de la IA para que te responda por tu nombre y considerando tus gustos y estado de ánimo.
- **Calculadora Matemática Integrada**: Resuelve cuentas numéricas avanzadas (*"cuánto es 15 * 4 + 10"*, *"2 a la 8"*).

---

## 5. 💻 Control de Computadora y Funcionalidades

Flow incluye comandos por voz o texto directo que ejecutan acciones en Windows:

### 📱 Tabla de Comandos Principales

| Categoría | Ejemplo de Comando | Acción Ejecutada |
| :--- | :--- | :--- |
| **Aplicaciones** | `"abrir chrome"`, `"abrir excel"`, `"cerrar notepad"` | Abre o cierra la aplicación solicitada. |
| **Volumen** | `"subir volumen"`, `"bajar volumen"`, `"silenciar"` | Ajusta los niveles de audio del sistema. |
| **Energía** | `"apagar pc"`, `"reiniciar pc"`, `"cancelar apagado"` | Programa o cancela el apagado de Windows en 10 seg. |
| **YouTube** | `"buscar en youtube música para estudiar"` | Abre el navegador con los resultados de búsqueda. |
| **Búsqueda Web** | `"buscar en google noticias de hoy"` | Abre una búsqueda directa en Google. |
| **Lectura OCR** | `"leé la pantalla"`, `"leer pantalla"` | Captura la pantalla actual y extrae el texto usando Tesseract OCR. |
| **Descarga Video**| `"descargar video de youtube..."` | Inicia la descarga del video vía `yt_dlp` en segundo plano. |

---

## 6. 🌐 Interfaz Web y Aplicación PWA

La interfaz (`static/index.html`) ha sido diseñada con estética **Glassmorphism / Neón Oscuro**:

- **Avatar de Neón Animado**: Un núcleo circular con anillos en órbita que reaccionan visualmente según el estado de la IA (*Escuchando*, *Pensando*, *Hablando*).
- **Voz y Reconocimiento**: Soporta entrada de voz por micrófono y respuesta hablada (Síntesis de voz).
- **Tarjetas de Memoria**: Muestran en tiempo real los datos que la IA ha aprendido de ti, permitiéndote eliminar cualquier recuerdo con un clic.
- **Instalación PWA**: Puedes presionar "Instalar Aplicación" en Chrome/Edge o "Agregar a Pantalla de Inicio" en tu celular para usar Flow como una App nativa.

---

## 7. ❓ Preguntas Frecuentes y Solución de Problemas

### 1. ¿Por qué abre en mi computadora pero fallaba en otras?
> **Solución aplicada**: Se eliminaron dependencias problemáticas como `pyaudio` que requerían compilación en C++, y se configuró `iniciar.bat` para descargar e instalar Python automáticamente si no está presente en el equipo.

### 2. ¿Qué pasa si el puerto 5000 está ocupado?
> **Solución automática**: El servidor detecta el puerto ocupado e intenta automáticamente con los puertos `5001`, `5002`, etc., informándote en la consola.

### 3. ¿Cómo conecto una IA más potente como Groq?
> 1. Consigue una clave gratuita en [console.groq.com](https://console.groq.com).
> 2. En la terminal o variable de entorno de tu PC, establece `GROQ_API_KEY=tu_clave_aqui`, o configúrala desde el menú de Ajustes de la web.

### 4. ¿Dónde se guardan los archivos generados por Flow?
> Todos los archivos creados o descargados se guardan automáticamente en tu carpeta personal: `C:\Users\<TuUsuario>\Flow_Archivos`.
