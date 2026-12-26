/* hx711_logger.ino (T-345, D-291): load-cell logger for TP-1, TP-21 and the lever rig. No library needed.
   Board: Nano V3 clone, ATmega328P, 5 V (BOM T9). Amplifier: HX711 (comes with the 10 kg cell, BOM G02).
   Wiring: HX711 VCC to 5V, GND to GND, DT to D2, SCK to D3. Cell: red E+, black E-, white A-, green A+ (check the cell's own sheet).
   Serial: 115200 baud. One line per reading: millis,raw,gf      Lines that start with # are messages.
   Commands (send one letter, or c and a number, then Enter):
     t        zero the cell with nothing on it (mean of 20 readings)
     c500     a known mass of 500 g is on the cell now: works out the scale and stores it in EEPROM
     p        print the zero and the scale
   HX711 data sheet: 24 bit two's complement, data ready when DT goes low, 25 clock pulses = channel A, gain 128.
   Not compiled and not run on hardware yet (no Arduino tools on this laptop): check it with the 100 nickels of TP-1 step 1 before the first propeller test. */
#include <EEPROM.h>
const uint8_t DT = 2, SCK_PIN = 3;
const uint32_t MAGIC = 0x41345445UL;
struct Cal { uint32_t magic; long zero; float perGram; } cal;

bool readRaw(long &v) {                       // false when no reading arrives within 0.5 s (10 readings per second is normal)
  uint32_t t0 = millis();
  while (digitalRead(DT)) if (millis() - t0 > 500) return false;
  uint32_t x = 0;
  noInterrupts();                             // the clock must not stay high for more than 60 us, or the chip goes to sleep
  for (uint8_t i = 0; i < 25; i++) {
    digitalWrite(SCK_PIN, HIGH); delayMicroseconds(1);
    if (i < 24) x = (x << 1) | digitalRead(DT);
    digitalWrite(SCK_PIN, LOW); delayMicroseconds(1);
  }
  interrupts();
  if (x & 0x800000UL) x |= 0xFF000000UL;      // sign
  v = (long)x;
  return true;
}

bool mean(uint8_t n, long &out) {
  int64_t s = 0; long v;
  for (uint8_t i = 0; i < n; i++) { if (!readRaw(v)) return false; s += v; }
  out = (long)(s / n);
  return true;
}

void show() {
  Serial.print(F("# zero ")); Serial.print(cal.zero);
  Serial.print(F(", counts per gram ")); Serial.println(cal.perGram, 4);
}

void command(String c) {
  c.trim(); long m;
  if (c == "t") {
    if (mean(20, m)) { cal.zero = m; EEPROM.put(0, cal); show(); } else Serial.println(F("# no reading from the HX711: check DT and SCK"));
  } else if (c.length() > 1 && c[0] == 'c') {
    float g = c.substring(1).toFloat();
    if (g <= 0) { Serial.println(F("# write the mass in grams after c, for example c500")); return; }
    if (!mean(20, m)) { Serial.println(F("# no reading from the HX711: check DT and SCK")); return; }
    if (m == cal.zero) { Serial.println(F("# the reading did not change: is the mass on the cell?")); return; }
    cal.perGram = (m - cal.zero) / g; EEPROM.put(0, cal); show();
  } else if (c == "p") show();
}

void setup() {
  pinMode(SCK_PIN, OUTPUT); digitalWrite(SCK_PIN, LOW); pinMode(DT, INPUT);
  Serial.begin(115200); Serial.setTimeout(50);
  EEPROM.get(0, cal);
  if (cal.magic != MAGIC || !(cal.perGram == cal.perGram) || cal.perGram == 0) {
    cal.magic = MAGIC; cal.zero = 0; cal.perGram = 1;
    Serial.println(F("# not calibrated: send t with nothing on the cell, then c500 with 500 g on it"));
  }
  show(); Serial.println(F("millis,raw,gf"));
}

void loop() {
  if (Serial.available()) command(Serial.readStringUntil('\n'));
  long v;
  if (!readRaw(v)) { Serial.println(F("# no reading from the HX711: check DT and SCK")); return; }
  Serial.print(millis()); Serial.print(','); Serial.print(v); Serial.print(','); Serial.println((v - cal.zero) / cal.perGram, 1);
}
