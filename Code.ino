#include <Servo.h>

Servo myservo1;
Servo myservo2;
int pos = 0;

const int trigPin = A2;
const int echoPin = A3;
const int buzzerPin = A4;

const float SOUND_SPEED_FACTOR = 58.2; 
const int OFFSET_CM = 0;               

int ultimaDistanciaValida = 400; 

void setup() {
  Serial.begin(9600);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(buzzerPin, OUTPUT);

  myservo1.attach(9);
  myservo2.attach(10);
}

void loop() {
  for (pos = 0; pos <= 180; pos += 1) {
    myservo1.write(pos);
    myservo2.write(pos);
    delay(20);

    int r[3];
    for (int i = 0; i < 3; i++) {
      digitalWrite(trigPin, LOW);
      delayMicroseconds(2);
      digitalWrite(trigPin, HIGH);
      delayMicroseconds(10);
      digitalWrite(trigPin, LOW);

      long duration = pulseIn(echoPin, HIGH, 20000);
      r[i] = (duration == 0) ? 400 : (static_cast<int>(duration / SOUND_SPEED_FACTOR) + OFFSET_CM);
      delay(15);
    }

    if (r[0] > r[1]) { int t = r[0]; r[0] = r[1]; r[1] = t; }
    if (r[1] > r[2]) { int t = r[1]; r[1] = r[2]; r[2] = t; }
    if (r[0] > r[1]) { int t = r[0]; r[0] = r[1]; r[1] = t; }
    int mediana = r[1];

    int distancia = mediana;
    if (ultimaDistanciaValida < 100 && mediana > (ultimaDistanciaValida + 50) && mediana < 400) {
      distancia = ultimaDistanciaValida;
    }
    ultimaDistanciaValida = mediana;

    if (distancia >= 5 && distancia < 192) {
      tone(buzzerPin, 1000);
    } else {
      noTone(buzzerPin);
    }

    Serial.print(pos);
    Serial.print(",");
    Serial.println(distancia);
  }

  delay(200);

  for (pos = 180; pos >= 0; pos -= 1) {
    myservo1.write(pos);
    myservo2.write(pos);
    delay(20);

    int r[3];
    for (int i = 0; i < 3; i++) {
      digitalWrite(trigPin, LOW);
      delayMicroseconds(2);
      digitalWrite(trigPin, HIGH);
      delayMicroseconds(10);
      digitalWrite(trigPin, LOW);

      long duration = pulseIn(echoPin, HIGH, 20000);
      r[i] = (duration == 0) ? 400 : (static_cast<int>(duration / SOUND_SPEED_FACTOR) + OFFSET_CM);
      delay(15);
    }

    if (r[0] > r[1]) { int t = r[0]; r[0] = r[1]; r[1] = t; }
    if (r[1] > r[2]) { int t = r[1]; r[1] = r[2]; r[2] = t; }
    if (r[0] > r[1]) { int t = r[0]; r[0] = r[1]; r[1] = t; }
    int mediana = r[1];

    int distancia = mediana;
    if (ultimaDistanciaValida < 100 && mediana > (ultimaDistanciaValida + 50) && mediana < 400) {
      distancia = ultimaDistanciaValida;
    }
    ultimaDistanciaValida = mediana;

    if (distancia >= 5 && distancia < 192) {
      tone(buzzerPin, 1000);
    } else {
      noTone(buzzerPin);
    }

    Serial.print(pos);
    Serial.print(",");
    Serial.println(distancia);
  }

  noTone(buzzerPin);
  myservo1.detach();
  myservo2.detach();
  delay(200);
  myservo1.attach(9);
  myservo2.attach(10);
}
