int ledPins[] = {2, 5, 19, 23, 13};

bool ledStates[] = {false,false,false,false,false};

void setup() {
    Serial.begin(9600);

    for (int i = 0; i < 5; i++) {
        pinMode(ledPins[i], OUTPUT);
        digitalWrite(ledPins[i], LOW);
    }
}
void update_leds() {

    for (int i = 0; i < 5; i++) {

        if (ledStates[i] == true) {
            digitalWrite(ledPins[i], HIGH);
        }
        else {
            digitalWrite(ledPins[i], LOW);
        }
    }
}
void control_led(int ledNumber, int states){
  if(ledNumber <1 || ledNumber > 5){
    return;
  }
  ledStates[ledNumber - 1] = states;

  update_leds();

}
void control_gesture(int fingersCount){
  if(fingersCount < 0 || fingersCount > 5){return;
  }
  for (int i=0; i<5; i++){
    if(i < fingersCount){
      ledStates[i] = true;
    }
    else{
      ledStates[i] = false;
    }
  }
  update_leds();
}
void control_all(int state) {

    for (int i = 0; i < 5; i++) {
        ledStates[i] = state;
    }

    update_leds();
}
void process_command(String command) {

    command.trim();

    if (command.startsWith("G:")) {
        int fingersCount = command.substring(2).toInt();
        control_gesture(fingersCount);
    }

    else if (command.startsWith("ALL:")) {
        int state = command.substring(4).toInt();
        control_all(state);
    }
    else if (command.startsWith("L:")) {

    int ledNumber = command.substring(2, 3).toInt();
    int state = command.substring(4).toInt();

    if (state == 0 || state == 1) {
        control_led(ledNumber, state);
    }
}
}
void loop() {

    if (Serial.available() > 0) {

        String command = Serial.readStringUntil('\n');

        process_command(command);
    }
}