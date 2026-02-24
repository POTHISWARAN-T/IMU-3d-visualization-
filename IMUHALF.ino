#include <SPI.h>
#include <Adafruit_BNO08x.h>

#define BNO_CS   5
#define BNO_INT  27
#define BNO_RST  26

Adafruit_BNO08x bno08x(BNO_RST);
sh2_SensorValue_t sensorValue;

SPIClass SPI_BNO(VSPI);

void setReports() {
  // Fast rotation vector (10 ms = 100 Hz)
  bno08x.enableReport(SH2_ROTATION_VECTOR, 10000);
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  SPI_BNO.begin(18, 19, 23, BNO_CS);

  if (!bno08x.begin_SPI(BNO_CS, BNO_INT, &SPI_BNO)) {
    Serial.println("BNO085 NOT FOUND!");
    while (1);
  }

  setReports();
}

void loop() {
  if (bno08x.getSensorEvent(&sensorValue)) {
    if (sensorValue.sensorId == SH2_ROTATION_VECTOR) {

      float qw = sensorValue.un.rotationVector.real;
      float qx = sensorValue.un.rotationVector.i;
      float qy = sensorValue.un.rotationVector.j;
      float qz = sensorValue.un.rotationVector.k;

      // 🔹 PURE CSV (NO TEXT, NO DELAY)
      Serial.print(qw, 6);
      Serial.print(",");
      Serial.print(qx, 6);
      Serial.print(",");
      Serial.print(qy, 6);
      Serial.print(",");
      Serial.println(qz, 6);
    }
  }
}
