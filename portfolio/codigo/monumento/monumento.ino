/*
 * ============================================================
 *  REPRODUCTOR MP3 CON SENSOR PIR
 * ============================================================
 * 
 *  CONEXIONES:
 *    - PIR:     VCC→5V, GND→GND, OUT→pin 7
 *    - DFPlayer: VCC→5V, GND→GND, RX→pin11 (con 1kΩ), TX→pin10
 *    - Parlante: SPK1 y SPK2 del DFPlayer
 * 
 *  FUNCIONAMIENTO:
 *    Al detectar presencia continua durante 3 segundos (se puede cambiar en presenceDuration), 
 *    reproduce la siguiente canción, pero solo si no está
 *    sonando ya un mp3 (evita cortes).
 * ============================================================
 */

// ----- Librerías necesarias -----
#include <SoftwareSerial.h>      // Para comunicación serie en pines digitales
#include <DFPlayerMini_Fast.h>   // Para controlar el DFPlayer, si no está instalado se tiene que ir a libraries manager y buscar dfplayermini_fast

// ----- Definición de pines -----
// Creamos un puerto serie software en los pines 10 (RX) y 11 (TX)
// OJO: el pin RX de Arduino se conecta al TX del DFPlayer, y el TX de Arduino al RX del DFPlayer.
SoftwareSerial DFPlayerSerial(10, 11);  // RX = pin10, TX = pin11

const int pirPin = 7;            // Pin donde está conectado el sensor PIR

// ----- Variables de tiempo -----
unsigned long presenceStartTime = 0;      // Momento en que el PIR se activó por primera vez
const unsigned long presenceDuration = 3000;  // 3 segundos (en milisegundos)

// ----- Objeto para el DFPlayer -----
DFPlayerMini_Fast myMP3;

// ----- Opción de depuración -----
bool serialDebug = true;  // Poner a false para silenciar los mensajes por el monitor serie

// ============================================================
//  SETUP (se ejecuta una vez al iniciar)
// ============================================================
void setup() {
  // Iniciar la comunicación con el DFPlayer a 9600 baudios
  DFPlayerSerial.begin(9600);

  // Iniciar el monitor serie (para ver mensajes en la PC)
  if (serialDebug) {
    Serial.begin(9600);
    Serial.println("=== INICIANDO SISTEMA ===");
  }

  // Intentar inicializar el DFPlayer
  if (!myMP3.begin(DFPlayerSerial)) {
    if (serialDebug) Serial.println("ERROR: No se pudo inicializar el DFPlayer");
    // Si falla, el programa se queda en un bucle infinito (mejor que funcione mal)
    while (true) {
      delay(1000);
    }
  }
  if (serialDebug) Serial.println("DFPlayer inicializado correctamente");

  // Configurar el pin del PIR como entrada digital
  pinMode(pirPin, INPUT);

  // Ajustar el volumen (rango 0-30)
  myMP3.volume(10);  // Valor 20 es un volumen medio-alto
  delay(50);

  if (serialDebug) Serial.println("Sistema listo. Esperando detección...");
}

// ============================================================
//  LOOP (se repite continuamente)
// ============================================================
void loop() {
  // Leer el estado del PIR (HIGH = detecta movimiento/persona)
  int pirState = digitalRead(pirPin);

  // ---- GESTIÓN DEL TEMPORIZADOR DE PRESENCIA ----
  if (pirState == HIGH) {
    // El PIR detecta a alguien
    // Si es la primera vez que se activa (startTime == 0), guardamos el instante
    if (presenceStartTime == 0) {
      presenceStartTime = millis();
      if (serialDebug) Serial.println("PIR activado - Iniciando conteo de 3 segundos");
    }
    // Si ya estábamos contando, no hacemos nada (se sigue acumulando tiempo)
  } else {
    // El PIR NO detecta a nadie (la persona se fue antes del tiempo de activación)
    // Reiniciamos el temporizador para que empiece de cero la próxima vez
    if (presenceStartTime != 0) {
      if (serialDebug) Serial.println("PIR desactivado - Reiniciando conteo");
    }
    presenceStartTime = 0;
  }

  // ---- COMPROBAR SI SE CUMPLIERON LOS 3 SEGUNDOS ----
  // Solo si startTime no es 0 y han pasado al menos 3 segundos
  if (presenceStartTime != 0 && (millis() - presenceStartTime) >= presenceDuration) {
    
    // ---- AVANZAR SOLO SI EL REPRODUCTOR ESTÁ LIBRE ----
    if (!myMP3.isPlaying()) {
      // El reproductor no está sonando - pasamos a la siguiente canción
      if (serialDebug) Serial.println("3 segundos cumplidos y reproductor libre. Siguiente canción.");
      myMP3.playNext();   // Reproduce el siguiente archivo (0002, 0003, ..., cuando llega al último por defecto el dfplayer vuelve al primero)
    } else {
      // El reproductor está ocupado - no hacemos nada, esperamos a que termine
      if (serialDebug) Serial.println("3 segundos cumplidos, pero reproductor ocupado. Esperando...");
    }

    // IMPORTANTE: Reiniciamos el contador para que no dispare cada 3 segundos
    // La próxima vez que se active deberá ser después de que la persona se haya ido y vuelto.
    presenceStartTime = 0;
  }

  // Pequeña pausa para evitar saturar el procesador y dar estabilidad al PIR
  delay(100);
}