// AD5628 DAC, called from the serial command parser in the .ino
// CS pins: DAC1 = GPIO7 (U14, lower), DAC2 = GPIO8 (U16, upper)
// SPI mode 1, 10 MHz

void enableDACReference(int dacnum) {
    int csPin = (dacnum == 1) ? 7 : 8;
    SPI.beginTransaction(SPISettings(10000000, MSBFIRST, SPI_MODE1));
    digitalWrite(csPin, LOW);
    SPI.transfer(7);
    SPI.transfer(0);
    SPI.transfer(0);
    SPI.transfer(0);
    digitalWrite(csPin, HIGH);
    delay(1);
    digitalWrite(csPin, LOW);
    SPI.transfer(8);
    SPI.transfer(0);
    SPI.transfer(0);
    SPI.transfer(1);
    digitalWrite(csPin, HIGH);
    SPI.endTransaction();
}

void setVoltageFromGUI(int dacnum, float voltage) {
    int csPin = (dacnum == 1) ? 7 : 8;

    int D = (int)(voltage / 5.00122 * 4096);   // 12-bit code
    D = constrain(D, 0, 4095);
    byte b1 = (0 << 4) | (D >> 8);             // address 0 = pin A, top 4 data bits
    byte b2 = D & 0xFF;                        // low 8 data bits

    SPI.beginTransaction(SPISettings(10000000, MSBFIRST, SPI_MODE1));
    digitalWrite(csPin, LOW);
    SPI.transfer(3);                           // command 3: write to and update DAC channel
    SPI.transfer(b1);
    SPI.transfer(b2);
    SPI.transfer(0);
    digitalWrite(csPin, HIGH);
    SPI.endTransaction();

    Serial.println("DAC:" + String(dacnum) + ":VOLT:" + String(voltage, 2) + ":OK");
}

void writeDACHighFromGUI(int dacnum) {         // pin A to full scale
    int csPin = (dacnum == 1) ? 7 : 8;
    SPI.beginTransaction(SPISettings(10000000, MSBFIRST, SPI_MODE1));
    digitalWrite(csPin, LOW);
    SPI.transfer(3);
    SPI.transfer(0x0F);
    SPI.transfer(0xFF);
    SPI.transfer(0);
    digitalWrite(csPin, HIGH);
    SPI.endTransaction();
    Serial.println("DAC:" + String(dacnum) + ":HIGH:OK");
}

void writeDACLowFromGUI(int dacnum) {          // pin A to zero
    int csPin = (dacnum == 1) ? 7 : 8;
    SPI.beginTransaction(SPISettings(10000000, MSBFIRST, SPI_MODE1));
    digitalWrite(csPin, LOW);
    SPI.transfer(3);
    SPI.transfer(0);
    SPI.transfer(0);
    SPI.transfer(0);
    digitalWrite(csPin, HIGH);
    SPI.endTransaction();
    Serial.println("DAC:" + String(dacnum) + ":LOW:OK");
}