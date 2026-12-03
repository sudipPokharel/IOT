
int ledPins[] = {2, 5, 19, 23, 13};

void setup() {
    Serial.begin(9600);

    for (int i = 0; i < 5; i++) {
        pinMode(ledPins[i], OUTPUT);
    }
}

void loop() {
    if (Serial.available() > 0) {

        int fingersCount = Serial.parseInt();

        if (fingersCount < 0 || fingersCount > 5) {
            return;
        }

        for (int i = 0; i < 5; i++) {

            if (i < fingersCount) {
                digitalWrite(ledPins[i], HIGH);
            } 
            else {
                digitalWrite(ledPins[i], LOW);
            }
        }
    }
}
