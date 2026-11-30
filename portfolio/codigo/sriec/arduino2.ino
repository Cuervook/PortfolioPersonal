#include <SPI.h>
#include <Ethernet.h>
#include <EthernetUdp.h>

byte mac[] = { 0xDE, 0xAD, 0xBE, 0xEF, 0xFE, 0xEE };
IPAddress ip(192, 168, 1, 101);
unsigned int puertoUDP = 8888;

EthernetUDP Udp;
char packetBuffer[UDP_TX_PACKET_MAX_SIZE];

const int SIREN_PIN = 6;  // Buzzer/Sirena en Pin 6
const int LED_PIN   = 13; // LED en Pin 13

unsigned long tiempoAlarmaActivada = 0;
bool alarmaActiva = false;
const unsigned long DURACION_ALARMA = 2000; // Activo por 2 segundos

void dispararAlertaLocal();

void setup() {
  pinMode(SIREN_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(SIREN_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  Serial.begin(9600);

  Ethernet.begin(mac, ip);
  Udp.begin(puertoUDP);

  Serial.print(F("[OK] Receptor escuchando en IP: "));
  Serial.println(Ethernet.localIP());
}

void loop() {
  // Temporizador de apagar buzzer/sirena
  if (alarmaActiva && (millis() - tiempoAlarmaActivada >= DURACION_ALARMA)) {
    digitalWrite(SIREN_PIN, LOW);
    noTone(SIREN_PIN);
    digitalWrite(LED_PIN, LOW);
    alarmaActiva = false;
  }

  // Recepción de paquetes UDP
  int packetSize = Udp.parsePacket();
  if (packetSize) {
    int len = Udp.read(packetBuffer, UDP_TX_PACKET_MAX_SIZE);
    if (len > 0) {
      packetBuffer[len] = 0;
    }

    // Se enciende ÚNICAMENTE si el mensaje es "HUELLA_CORRECTA"
    if (strcmp(packetBuffer, "HUELLA_CORRECTA") == 0) {
      dispararAlertaLocal();
    }
  }
}

void dispararAlertaLocal() {
  digitalWrite(LED_PIN, HIGH);
  digitalWrite(SIREN_PIN, HIGH);
  tone(SIREN_PIN, 2400); 
  
  alarmaActiva = true;
  tiempoAlarmaActivada = millis();
}
