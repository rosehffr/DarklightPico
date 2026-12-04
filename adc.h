// MAX1229 ADC
// Pins: SCLK = GPIO2, DIN = GPIO3, DOUT = GPIO4, CS_ADC = GPIO6.

int readADC(int channel) {
    byte convByte = 0x80 | (channel << 3) | 0x06;

    SPI.beginTransaction(SPISettings(4800000, MSBFIRST, SPI_MODE0));
    digitalWrite(6, LOW);
    SPI.transfer(convByte);
    digitalWrite(6, HIGH);
    SPI.endTransaction();

    delayMicroseconds(100); 

    SPI.beginTransaction(SPISettings(4800000, MSBFIRST, SPI_MODE0));
    digitalWrite(6, LOW);
    byte high = SPI.transfer(0);
    byte low = SPI.transfer(0);
    digitalWrite(6, HIGH);
    SPI.endTransaction();

    return ((high & 0x0F) << 8) | low;  // 12-bit result, 4 leading zeros
}

void adcReadFromGUI(int channel) {
    int raw = readADC(channel);
    float voltage = (raw / 4096.0) * 2.5;  // internal 2.5 V reference
    Serial.println("ADC:" + String(channel) + ":" + String(raw) + ":" + String(voltage, 4));
}