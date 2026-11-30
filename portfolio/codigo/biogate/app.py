import customtkinter as ctk
import socket
import threading
import urllib.request
import urllib.parse
from datetime import datetime
from tkinter import messagebox

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Configuración de red basada estrictamente en tu firmware de Arduino
ARDUINO_IP = "192.168.1.100"  # IP fija del Arduino 1
PC_IP = "192.168.1.50"        # IP de la PC definida en el Arduino
UDP_PORT = 8888

class BioGateApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("BIO-GATE 360 - Consola de Control")
        self.geometry("950x600")
        self.configure(fg_color="#1e1e2e")

        # --- TABS / PESTAÑAS ---
        self.tabview = ctk.CTkTabview(self, fg_color="#11111b")
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_monitor = self.tabview.add("Monitoreo en Vivo")
        self.tab_usuarios = self.tabview.add("Gestión Web (Arduino)")

        self.setup_monitor_tab()
        self.setup_usuarios_tab()

        # --- HILO DE ESCUCHA UDP ---
        self.is_running = True
        threading.Thread(target=self.escuchar_udp, daemon=True).start()

    def setup_monitor_tab(self):
        self.lbl_mon = ctk.CTkLabel(self.tab_monitor, text="Registro de Accesos en Tiempo Real (UDP)", font=("Arial", 16, "bold"))
        self.lbl_mon.pack(pady=10)

        self.textbox = ctk.CTkTextbox(self.tab_monitor, width=880, height=440, fg_color="#1a1a24", text_color="#00ffcc", font=("Consolas", 12))
        self.textbox.pack(pady=5)
        self.textbox.insert("end", f"[SISTEMA] Escuchando paquetes UDP en {PC_IP}:{UDP_PORT}...\n")

    def setup_usuarios_tab(self):
        # Formulario para registrar huella mediante el servidor web del Arduino
        frame_form = ctk.CTkFrame(self.tab_usuarios, fg_color="#1e1e2e")
        frame_form.pack(pady=20, fill="x", padx=20)

        ctk.CTkLabel(frame_form, text="ID Huella (1-50):").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_id = ctk.CTkEntry(frame_form, width=80)
        self.entry_id.grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(frame_form, text="Nombre:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_nombre = ctk.CTkEntry(frame_form, width=150)
        self.entry_nombre.grid(row=0, column=3, padx=5, pady=5)

        btn_enrolar = ctk.CTkButton(frame_form, text="Registrar en Arduino", fg_color="#2ecc71", command=self.enviar_enrolamiento_web)
        btn_enrolar.grid(row=0, column=4, padx=15, pady=5)

        # Sección para eliminar huella del Arduino
        frame_del = ctk.CTkFrame(self.tab_usuarios, fg_color="#1e1e2e")
        frame_del.pack(pady=10, fill="x", padx=20)

        ctk.CTkLabel(frame_del, text="ID a Borrar:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_del_id = ctk.CTkEntry(frame_del, width=80)
        self.entry_del_id.grid(row=0, column=1, padx=5, pady=5)

        btn_eliminar = ctk.CTkButton(frame_del, text="Eliminar del Arduino", fg_color="#e74c3c", command=self.enviar_borrado_web)
        btn_eliminar.grid(row=0, column=2, padx=15, pady=5)

        # Instrucciones visuales para el operador
        info_text = (
            "\n--- INSTRUCCIONES DE OPERACIÓN ---\n"
            "1. Al hacer clic en 'Registrar en Arduino', la app se comunicará por HTTP con la placa.\n"
            "2. Deberás apoyar el dedo dos veces en el sensor físico del Arduino cuando este lo requiera.\n"
            "3. Los eventos de acceso (permitido o desconocido) se mostrarán automáticamente en la pestaña de Monitoreo."
        )
        self.lbl_info = ctk.CTkLabel(self.tab_usuarios, text=info_text, justify="left", font=("Arial", 11), text_color="#aaaaaa")
        self.lbl_info.pack(pady=20, padx=20, anchor="w")

    def enviar_enrolamiento_web(self):
        uid = self.entry_id.get().strip()
        nombre = self.entry_nombre.get().strip()

        if not uid or not nombre:
            messagebox.showerror("Error", "Completá el ID y el nombre.")
            return

        try:
            nombre_codificado = urllib.parse.quote(nombre)
            url = f"http://{ARDUINO_IP}/agregar?id={uid}&nombre={nombre_codificado}"
            
            messagebox.itemconfig = messagebox.showinfo("Aviso", "Enviando orden al Arduino. ¡Apoyá el dedo en el sensor cuando te lo pida!")
            
            # Petición HTTP GET al servidor del Arduino con timeout de 15s (espera a que el usuario apoye el dedo)
            req = urllib.request.urlopen(url, timeout=15)
            html_resp = req.read().decode("utf-8")

            if "Huella Registrada" in html_resp:
                messagebox.showinfo("Éxito", f"¡Huella ID {uid} ({nombre}) registrada con éxito en el Arduino!")
                self.entry_id.delete(0, "end")
                self.entry_nombre.delete(0, "end")
            else:
                messagebox.showerror("Error", "El Arduino respondió pero hubo un fallo al enrolar la huella.")
        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo comunicar con el Arduino en {ARDUINO_IP}:\n{e}")

    def enviar_borrado_web(self):
        uid = self.entry_del_id.get().strip()
        if not uid:
            messagebox.showerror("Error", "Ingresá el ID que deseas borrar.")
            return

        try:
            url = f"http://{ARDUINO_IP}/borrar?id={uid}"
            req = urllib.request.urlopen(url, timeout=5)
            html_resp = req.read().decode("utf-8")

            if "Huella Eliminada" in html_resp:
                messagebox.showinfo("Éxito", f"Huella con ID {uid} eliminada del sensor.")
                self.entry_del_id.delete(0, "end")
            else:
                messagebox.showerror("Error", "No se pudo borrar la huella en el Arduino.")
        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo comunicar con el Arduino:\n{e}")

    def escuchar_udp(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((PC_IP, UDP_PORT))
        except Exception as e:
            print(f"Error al hacer bind en UDP: {e}")
            return

        while self.is_running:
            try:
                data, addr = sock.recvfrom(1024)
                msg = data.decode("utf-8").strip()
                t = datetime.now().strftime("%H:%M:%S")

                # El Arduino envía formato: "ACCESO:X" (donde X es el ID o 0 si es desconocido)
                if msg.startswith("ACCESO:"):
                    id_ingreso = msg.split(":")[1]
                    if id_ingreso == "0":
                        texto = f"[{t}] 🚨 ACCESO DENEGADO (Huella Desconocida) desde {addr[0]}\n"
                    else:
                        texto = f"[{t}] ✅ ACCESO PERMITIDO -> Usuario ID: {id_ingreso} (IP: {addr[0]})\n"
                else:
                    texto = f"[{t}] Mensaje de {addr[0]}: {msg}\n"

                self.root.after(0, lambda t=texto: self.textbox.insert("end", t))
                self.root.after(0, lambda: self.textbox.see("end"))
            except Exception:
                break

if __name__ == "__main__":
    app = BioGateApp()
    app.mainloop()