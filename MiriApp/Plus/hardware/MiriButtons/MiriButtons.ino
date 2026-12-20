// ESP32-C3 SuperMini. Enable USB CDC On Boot and use momentary switches to GND.
struct Button {
  uint8_t pin;
  const char *command;
  bool sample, stable;
  unsigned long changed;
};
Button buttons[] = {{4, "MUTE", HIGH, HIGH, 0}, {5, "READ", HIGH, HIGH, 0}};

void setup() {
  Serial.begin(115200);
  for (auto &b : buttons) {
    pinMode(b.pin, INPUT_PULLUP);
    b.sample = b.stable = digitalRead(b.pin);
  }
}

void loop() {
  unsigned long now = millis();
  for (auto &b : buttons) {
    bool level = digitalRead(b.pin);
    if (level != b.sample) {
      b.sample = level;
      b.changed = now;
    }
    if (now - b.changed >= 35 && level != b.stable) {
      b.stable = level;
      if (level == LOW) Serial.println(b.command);
    }
  }
  delay(3);
}
