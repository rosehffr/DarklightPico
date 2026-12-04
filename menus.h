// Serial command handlers for the GUI: LEDs and DAC power.
// LEDs 1-4 are on GPIO10-13, active low (LOW = on).

void LEDGUI(int lednum) {
  if (lednum < 1 || lednum > 4) return;
  int pin = lednum + 9;
  if (digitalRead(pin) == HIGH) {
    digitalWrite(pin, LOW);
    Serial.println("LED:" + String(lednum) + " is on.");
  } else {
    digitalWrite(pin, HIGH);
    Serial.println("LED:" + String(lednum) + " is off.");
  }
}

// AD5628 power-up/down command (0100):
void dacPowerCommand(int dacnum, byte mode) {
  int csPin = (dacnum == 1) ? 7 : 8;
  SPI.beginTransaction(SPISettings(10000000, MSBFIRST, SPI_MODE1));
  digitalWrite(csPin, LOW);
  SPI.transfer(0x04);   
  SPI.transfer(0x00);  
  SPI.transfer(mode); 
  SPI.transfer(0xFF);   
  digitalWrite(csPin, HIGH);
  SPI.endTransaction();
}

void DACPowerFromGUI(int dacnum) {
  dacPowerCommand(dacnum, 0x00);  
  Serial.println("DAC:" + String(dacnum) + ":POWER:ON");
}

void DACPowerOffFromGUI(int dacnum) {
  dacPowerCommand(dacnum, 0x01);  
  Serial.println("DAC:" + String(dacnum) + ":POWER:OFF");
}