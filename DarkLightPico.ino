#include <SPI.h>
#include "menus.h"
#include "DACcontrols.h"
#include "adc.h"

void setup() {
  pinMode(2, OUTPUT);     // ADC / DAC SCLK
  pinMode(3, OUTPUT);     // ADC / DAC DIN (MOSI)
  pinMode(4, INPUT);      // ADC DOUT (MISO)
  pinMode(6, OUTPUT);     // ADC CS
  pinMode(7, OUTPUT);     // DAC1 CS (U14, lower)
  pinMode(8, OUTPUT);     // DAC2 CS (U16, upper)
  pinMode(10, OUTPUT);    // LED1
  pinMode(11, OUTPUT);    // LED2
  pinMode(12, OUTPUT);    // LED3
  pinMode(13, OUTPUT);    // LED4
  SPI.setSCK(2);          // GP2 = SCK
  SPI.setTX(3);           // GP3 = DIN
  SPI.setRX(4);           // GP4 = DOUT
  digitalWrite(6, HIGH);  // chip selects idle high
  digitalWrite(7, HIGH);
  digitalWrite(8, HIGH);
  Serial.begin(9600);
  SPI.begin(false);       // no hardware CS
  enableDACReference(1);
  enableDACReference(2);
}

bool validDac(int dacnum) {
  if (dacnum == 1 || dacnum == 2) return true;
  Serial.println("ERR:BAD_DAC");
  return false;
}

void loop() {
  if (!Serial.available()) return;

  String cmd = Serial.readStringUntil('\n');
  cmd.trim();

  if (cmd.startsWith("LED:")) {
    LEDGUI(cmd.substring(4).toInt());
  }
  else if (cmd.startsWith("DAC:POWER:ON:")) {
    int dacnum = cmd.substring(13).toInt();
    if (validDac(dacnum)) DACPowerFromGUI(dacnum);
  }
  else if (cmd.startsWith("DAC:POWER:OFF:")) {
    int dacnum = cmd.substring(14).toInt();
    if (validDac(dacnum)) DACPowerOffFromGUI(dacnum);
  }
  else if (cmd.startsWith("DAC:VOLT:")) {        
    int dacnum = cmd.substring(9, 10).toInt();
    float voltage = cmd.substring(11).toFloat();
    if (validDac(dacnum)) setVoltageFromGUI(dacnum, voltage);
  }
  else if (cmd.startsWith("DAC:HIGH:")) {
    int dacnum = cmd.substring(9).toInt();
    if (validDac(dacnum)) writeDACHighFromGUI(dacnum);
  }
  else if (cmd.startsWith("DAC:LOW:")) {
    int dacnum = cmd.substring(8).toInt();
    if (validDac(dacnum)) writeDACLowFromGUI(dacnum);
  }
  else if (cmd.startsWith("ADC:READ:")) {
    int channel = cmd.substring(9).toInt();
    if (channel >= 0 && channel <= 11) adcReadFromGUI(channel);
    else Serial.println("ERR:BAD_ADC_CHANNEL");
  }
  else if (cmd.length() > 0) {
    Serial.println("ERR:UNKNOWN_CMD");
  }
}