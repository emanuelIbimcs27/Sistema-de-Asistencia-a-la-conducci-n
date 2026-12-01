#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <ArduinoJson.h>
#include <ESPmDNS.h>

// ==========================================
// CONFIGURACION WIFI
// ==========================================

const char* WIFI_SSID = "TU_RED_WIFI";
const char* WIFI_PASSWORD = "TU_CONTRASENA_WIFI";

const char* DEVICE_NAME = "Semaforo-2";

// ==========================================
// CONFIGURACION IP FIJA
// ==========================================

// IP propuesta para Semaforo-3
IPAddress local_IP(192, 168, 2, 202);

// Direccion del router
IPAddress gateway(192, 168, 2, 1);

// Mascara de subred
IPAddress subnet(255, 255, 255, 0);

// Servidores DNS
IPAddress primaryDNS(8, 8, 8, 8);
IPAddress secondaryDNS(8, 8, 4, 4);

// ==========================================
// GPIO SEMAFORO - TRANSISTORES NPN 2N2222
// ==========================================

#define VERDE 18
#define AMARILLO 19
#define ROJO 15

// GPIO INDICADORES
#define IND_VERDE 32
#define IND_AMARILLO 26
#define IND_ROJO 25

// HIGH = ENCENDIDO
// LOW  = APAGADO

// ==========================================
// COLORES
// ==========================================

enum Color : uint8_t {
  GREEN = 0,
  YELLOW = 1,
  RED = 2,
  OFF = 3
};

Color currentColor = OFF;
uint32_t sequenceNumber = 0;

WebServer server(80);

// ==========================================
// VARIABLES WIFI
// ==========================================

bool estabaConectado = false;

unsigned long ultimoIntentoWiFi = 0;

const unsigned long TIEMPO_REINTENTO = 5000;

// ==========================================
// APAGAR TODOS LOS LEDS
// ==========================================

void apagarTodos() {

  digitalWrite(VERDE, LOW);
  digitalWrite(AMARILLO, LOW);
  digitalWrite(ROJO, LOW);

  digitalWrite(IND_VERDE, LOW);
  digitalWrite(IND_AMARILLO, LOW);
  digitalWrite(IND_ROJO, LOW);
}

// ==========================================
// NOMBRE DEL COLOR
// ==========================================

const char* colorName(Color c) {

  switch (c) {

    case GREEN:
      return "green";

    case YELLOW:
      return "yellow";

    case RED:
      return "red";

    default:
      return "off";
  }
}

// ==========================================
// CONVERTIR TEXTO A COLOR
// ==========================================

bool parseColor(String s, Color &out) {

  s.toLowerCase();

  if (s == "green") {
    out = GREEN;
  }
  else if (s == "yellow") {
    out = YELLOW;
  }
  else if (s == "red") {
    out = RED;
  }
  else if (s == "off") {
    out = OFF;
  }
  else {
    return false;
  }

  return true;
}

// ==========================================
// ACTIVAR COLOR
// ==========================================

void applyColor(Color c) {

  // Primero apagar todos
  apagarTodos();

  switch (c) {

    case GREEN:

      digitalWrite(VERDE, HIGH);
      digitalWrite(IND_VERDE, HIGH);
      break;

    case YELLOW:

      digitalWrite(AMARILLO, HIGH);
      digitalWrite(IND_AMARILLO, HIGH);
      break;

    case RED:

      digitalWrite(ROJO, HIGH);
      digitalWrite(IND_ROJO, HIGH);
      break;

    case OFF:

      // Todos apagados
      break;
  }

  currentColor = c;
  sequenceNumber++;

  Serial.println();
  Serial.println("==========================");

  Serial.print("Color solicitado: ");
  Serial.println(colorName(c));

  Serial.print("GPIO 18 VERDE: ");
  Serial.println(digitalRead(VERDE));

  Serial.print("GPIO 19 AMARILLO: ");
  Serial.println(digitalRead(AMARILLO));

  Serial.print("GPIO 17 ROJO: ");
  Serial.println(digitalRead(ROJO));

  Serial.println("==========================");
}

// ==========================================
// CORS
// ==========================================

void sendCors() {

  server.sendHeader(
    "Access-Control-Allow-Origin",
    "*"
  );

  server.sendHeader(
    "Access-Control-Allow-Headers",
    "Content-Type"
  );

  server.sendHeader(
    "Access-Control-Allow-Methods",
    "GET,POST,OPTIONS"
  );
}

// ==========================================
// RESPUESTA DE ESTADO
// ==========================================

void sendState() {

  sendCors();

  StaticJsonDocument<320> doc;

  doc["device"] = DEVICE_NAME;

  doc["color"] = colorName(currentColor);

  doc["seq"] = sequenceNumber;

  doc["ip"] = WiFi.localIP().toString();

  doc["gateway"] = WiFi.gatewayIP().toString();

  doc["subnet"] = WiFi.subnetMask().toString();

  doc["mac"] = WiFi.macAddress();

  doc["rssi"] = WiFi.RSSI();

  String respuesta;
  serializeJson(doc, respuesta);

  server.send(
    200,
    "application/json",
    respuesta
  );
}

// ==========================================
// RECIBIR COMANDOS DESDE FLASK
// ==========================================

void handleColor() {

  sendCors();

  if (!server.hasArg("plain")) {

    server.send(
      400,
      "application/json",
      "{\"error\":\"missing_body\"}"
    );

    return;
  }

  StaticJsonDocument<128> doc;

  DeserializationError error =
    deserializeJson(
      doc,
      server.arg("plain")
    );

  if (
    error ||
    !doc["color"].is<const char*>()
  ) {

    server.send(
      400,
      "application/json",
      "{\"error\":\"invalid_json\"}"
    );

    return;
  }

  String color = doc["color"].as<String>();

  Color requested;

  if (!parseColor(color, requested)) {

    server.send(
      400,
      "application/json",
      "{\"error\":\"invalid_color\"}"
    );

    return;
  }

  applyColor(requested);

  Serial.print("Orden recibida desde Flask: ");
  Serial.println(color);

  sendState();
}

// ==========================================
// INFORMACION WIFI
// ==========================================

void imprimirInformacionRed() {

  Serial.println();
  Serial.println("==============================");
  Serial.println("ESP32 CONECTADA A WIFI");
  Serial.println("==============================");

  Serial.print("Dispositivo: ");
  Serial.println(DEVICE_NAME);

  Serial.print("SSID: ");
  Serial.println(WiFi.SSID());

  Serial.print("IP FIJA ESP32: ");
  Serial.println(WiFi.localIP());

  Serial.print("Gateway: ");
  Serial.println(WiFi.gatewayIP());

  Serial.print("Mascara: ");
  Serial.println(WiFi.subnetMask());

  Serial.print("DNS: ");
  Serial.println(WiFi.dnsIP());

  Serial.print("MAC: ");
  Serial.println(WiFi.macAddress());

  Serial.print("RSSI: ");
  Serial.println(WiFi.RSSI());

  Serial.print("API STATE: http://");
  Serial.print(WiFi.localIP());
  Serial.println("/api/state");

  Serial.print("API COLOR: http://");
  Serial.print(WiFi.localIP());
  Serial.println("/api/color");

  Serial.println("==============================");
}

// ==========================================
// CONECTAR WIFI CON IP FIJA
// ==========================================

void conectarWiFi() {

  Serial.println();
  Serial.println("==============================");
  Serial.println("CONECTANDO A QUANSER");
  Serial.println("==============================");

  WiFi.mode(WIFI_STA);

  WiFi.setSleep(false);

  WiFi.setHostname(DEVICE_NAME);

  // Configurar IP fija ANTES de WiFi.begin()
  if (!WiFi.config(
        local_IP,
        gateway,
        subnet,
        primaryDNS,
        secondaryDNS
      )) {

    Serial.println(
      "ERROR: No se pudo configurar IP fija"
    );

    return;
  }

  Serial.print("IP solicitada: ");
  Serial.println(local_IP);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  Serial.print("Conectando");

  unsigned long inicio = millis();

  while (
    WiFi.status() != WL_CONNECTED &&
    millis() - inicio < 30000
  ) {

    delay(500);
    Serial.print(".");
  }

  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {

    estabaConectado = true;

    imprimirInformacionRed();
  }
  else {

    Serial.println(
      "ERROR: No se pudo conectar al WiFi"
    );
  }
}

// ==========================================
// SETUP
// ==========================================

void setup() {

  Serial.begin(115200);
  delay(500);

  Serial.println();
  Serial.println("INICIANDO SEMAFORO 3 - NPN");

  // Preparar niveles apagados
  digitalWrite(VERDE, LOW);
  digitalWrite(AMARILLO, LOW);
  digitalWrite(ROJO, LOW);

  digitalWrite(IND_VERDE, LOW);
  digitalWrite(IND_AMARILLO, LOW);
  digitalWrite(IND_ROJO, LOW);

  // Configurar GPIO como salidas
  pinMode(VERDE, OUTPUT);
  pinMode(AMARILLO, OUTPUT);
  pinMode(ROJO, OUTPUT);

  pinMode(IND_VERDE, OUTPUT);
  pinMode(IND_AMARILLO, OUTPUT);
  pinMode(IND_ROJO, OUTPUT);

  // Iniciar en rojo
  applyColor(RED);

  // Conectar a Quanser con IP fija
  conectarWiFi();

  // ========================================
  // CONFIGURAR API
  // ========================================

  server.on("/", HTTP_GET, []() {

    sendCors();

    server.send(
      200,
      "application/json",
      "{\"status\":\"online\"}"
    );
  });

  server.on(
    "/api/state",
    HTTP_GET,
    sendState
  );

  server.on(
    "/api/color",
    HTTP_POST,
    handleColor
  );

  server.on(
    "/api/state",
    HTTP_OPTIONS,
    []() {

      sendCors();
      server.send(204);
    }
  );

  server.on(
    "/api/color",
    HTTP_OPTIONS,
    []() {

      sendCors();
      server.send(204);
    }
  );

  server.onNotFound([]() {

    sendCors();

    server.send(
      404,
      "application/json",
      "{\"error\":\"not_found\"}"
    );
  });

  server.begin();

  // Iniciar mDNS
  if (WiFi.status() == WL_CONNECTED) {

    if (MDNS.begin(DEVICE_NAME)) {

      MDNS.addService("http", "tcp", 80);
    }
  }

  Serial.println("Servidor HTTP iniciado");
}

// ==========================================
// LOOP
// ==========================================

void loop() {

  // Atender solicitudes Flask
  server.handleClient();

  bool conectado =
    WiFi.status() == WL_CONNECTED;

  // WiFi reconectado
  if (conectado && !estabaConectado) {

    estabaConectado = true;

    imprimirInformacionRed();

    MDNS.end();

    if (MDNS.begin(DEVICE_NAME)) {

      MDNS.addService("http", "tcp", 80);
    }
  }

  // Detectar desconexion
  if (!conectado && estabaConectado) {

    estabaConectado = false;

    Serial.println("WiFi desconectado");
  }

  // Reconectar automaticamente
  if (
    !conectado &&
    millis() - ultimoIntentoWiFi >=
      TIEMPO_REINTENTO
  ) {

    ultimoIntentoWiFi = millis();

    Serial.println("Intentando reconectar...");

    WiFi.reconnect();
  }

  delay(2);
}