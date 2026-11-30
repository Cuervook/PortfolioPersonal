#include <SoftwareSerial.h>
#include <Adafruit_Fingerprint.h>
#include <EEPROM.h>

// Sensor AS608 en Pines 2 (Rx) y 3 (Tx)
SoftwareSerial mySerial(2, 3);
Adafruit_Fingerprint finger = Adafruit_Fingerprint(&mySerial);

void setup() {
  Serial.begin(9600);
  while (!Serial); // Espera la apertura del Monitor Serie
  delay(100);

  Serial.println(F("\n=========================================="));
  Serial.println(F("     GESTOR DE HUELLAS - BIO-GATE 360     "));
  Serial.println(F("=========================================="));

  finger.begin(57600);
  if (finger.verifyPassword()) {
    Serial.println(F("[OK] Sensor AS608 detectado."));
  } else {
    Serial.println(F("[ERROR] No se pudo encontrar el sensor AS608."));
    while (1) { delay(1); }
  }
}

void loop() {
  mostrarMenu();
  
  while (!Serial.available());
  char opcion = Serial.read();
  limpiarBufferSerial();

  if (opcion == '1') {
    agregarHuella();
  } else if (opcion == '2') {
    eliminarHuella();
  } else if (opcion == '3') {
    listarHuellasEEPROM();
  } else {
    Serial.println(F("\n[!] Opción no válida. Intenta de nuevo."));
  }
}

void mostrarMenu() {
  Serial.println(F("\n------------------------------------------"));
  Serial.println(F("Elige una opción en el Monitor Serie:"));
  Serial.println(F(" 1. AGREGAR / ENROLAR nueva huella"));
  Serial.println(F(" 2. ELIMINAR huella por ID"));
  Serial.println(F(" 3. LISTAR huellas guardadas en EEPROM"));
  Serial.println(F("------------------------------------------"));
  Serial.print(F("Opción > "));
}

// ==========================================
// 1. AGREGAR HUELLA Y NOMBRE EN EEPROM
// ==========================================
void agregarHuella() {
  Serial.println(F("\n--- MÓDULO AGREGAR HUELLA ---"));
  Serial.print(F("Ingresa un número ID (1 a 127): "));
  int id = leerNumero();

  if (id < 1 || id > 127) {
    Serial.println(F("[!] ID no válido. Debe estar entre 1 y 127."));
    return;
  }

  Serial.print(F("Ingresa el Nombre del Usuario (máx 15 letras): "));
  String nombre = leerTexto();
  
  if (nombre.length() == 0) {
    nombre = "Usuario_" + String(id);
  }

  Serial.print(F("Iniciando registro para ID #"));
  Serial.print(id);
  Serial.print(F(" ("));
  Serial.print(nombre);
  Serial.println(F(")..."));

  if (enrolarHuellaSensor(id)) {
    guardarNombreEEPROM(id, nombre);
    Serial.println(F("\n[ÉXITO] ¡Huella y Nombre registrados correctamente!"));
  } else {
    Serial.println(F("\n[ERROR] Falló el registro de la huella en el sensor."));
  }
}

bool enrolarHuellaSensor(int id) {
  int p = -1;
  Serial.println(F("-> Coloca el dedo en el sensor..."));
  while (p != FINGERPRINT_OK) {
    p = finger.getImage();
    if (p == FINGERPRINT_NOFINGER) Serial.print(F("."));
    delay(200);
  }
  Serial.println(F("\n[1/2] Imagen tomada."));

  p = finger.image2Tz(1);
  if (p != FINGERPRINT_OK) return false;

  Serial.println(F("-> Retira el dedo del sensor..."));
  delay(2000);
  p = 0;
  while (p != FINGERPRINT_NOFINGER) {
    p = finger.getImage();
    delay(200);
  }

  Serial.println(F("-> Vuelve a colocar el MISMO dedo..."));
  p = -1;
  while (p != FINGERPRINT_OK) {
    p = finger.getImage();
    if (p == FINGERPRINT_NOFINGER) Serial.print(F("."));
    delay(200);
  }
  Serial.println(F("\n[2/2] Segunda imagen tomada."));

  p = finger.image2Tz(2);
  if (p != FINGERPRINT_OK) return false;

  p = finger.createModel();
  if (p != FINGERPRINT_OK) {
    Serial.println(F("[!] Las muestras no coinciden. Intenta de nuevo."));
    return false;
  }

  p = finger.storeModel(id);
  return (p == FINGERPRINT_OK);
}

// ==========================================
// 2. ELIMINAR HUELLA Y DATOS DE EEPROM
// ==========================================
void eliminarHuella() {
  Serial.println(F("\n--- MÓDULO ELIMINAR HUELLA ---"));
  Serial.print(F("Ingresa el ID de la huella a borrar (1 a 127): "));
  int id = leerNumero();

  if (id < 1 || id > 127) {
    Serial.println(F("[!] ID inválido."));
    return;
  }

  uint8_t p = finger.deleteModel(id);

  if (p == FINGERPRINT_OK) {
    borrarNombreEEPROM(id);
    Serial.print(F("\n[ÉXITO] Huella e ID #"));
    Serial.print(id);
    Serial.println(F(" borrados correctamente del sensor y memoria."));
  } else {
    Serial.print(F("\n[ERROR] No se pudo borrar el ID #"));
    Serial.print(id);
    Serial.println(F(". Tal vez no estaba registrado."));
  }
}

// ==========================================
// FUNCIONES AUXILIARES EEPROM Y SERIAL
// ==========================================
void guardarNombreEEPROM(int id, String nombre) {
  int direccion = id * 16;
  for (int i = 0; i < 15; i++) {
    if (i < nombre.length()) {
      EEPROM.write(direccion + i, nombre[i]);
    } else {
      EEPROM.write(direccion + i, '\0');
    }
  }
  EEPROM.write(direccion + 15, '\0');
}

void borrarNombreEEPROM(int id) {
  int direccion = id * 16;
  for (int i = 0; i < 16; i++) {
    EEPROM.write(direccion + i, 0xFF);
  }
}

void listarHuellasEEPROM() {
  Serial.println(F("\n--- LISTADO DE REGISTROS EN EEPROM ---"));
  for (int id = 1; id <= 127; id++) {
    int direccion = id * 16;
    char buffer[16];
    for (int i = 0; i < 16; i++) {
      buffer[i] = EEPROM.read(direccion + i);
    }
    buffer[15] = '\0';

    if (buffer[0] != 0xFF && buffer[0] != '\0') {
      Serial.print(F("ID #"));
      Serial.print(id);
      Serial.print(F(": "));
      Serial.println(buffer);
    }
  }
  Serial.println(F("--------------------------------------"));
}

int leerNumero() {
  while (!Serial.available());
  int num = Serial.parseInt();
  limpiarBufferSerial();
  return num;
}

String leerTexto() {
  while (!Serial.available());
  String txt = Serial.readStringUntil('\n');
  txt.trim();
  return txt;
}

void limpiarBufferSerial() {
  while (Serial.available()) Serial.read();
}
