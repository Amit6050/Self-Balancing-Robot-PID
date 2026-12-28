// Uno, MPU6050 at 0x68, TB6612FNG. Bench prototype only.
#include <Wire.h>
#include <math.h>
const byte imu=0x68, standby=4;
float angle=0, bias=0, integral=0;
bool armed=false, ready=false;
unsigned long lastTick;

void stopDrive(){
  digitalWrite(standby, LOW);
  analogWrite(5,0);
  analogWrite(6,0);
  armed=false;
  integral=0;
}

bool writeReg(byte reg, byte value){
  Wire.beginTransmission(imu);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission()==0;
}

int16_t wordRead(){
  uint16_t hi=Wire.read();
  return (int16_t)((hi<<8) | Wire.read());
}

bool sample(float &tilt, float &gyro){
  Wire.beginTransmission(imu);
  Wire.write(0x3B);
  if(Wire.endTransmission(false) || Wire.requestFrom(imu,(byte)14)!=14) return false;
  int16_t x=wordRead();
  wordRead();
  int16_t z=wordRead();
  wordRead();
  wordRead();
  gyro=wordRead()/131.0f;
  wordRead();
  if(x==0 && z==0) return false;
  tilt=atan2(-(float)x,(float)z)*57.29578f;
  return true;
}

void setup(){
  for(byte pin=4;pin<=10;pin++) pinMode(pin,OUTPUT);
  pinMode(12,INPUT_PULLUP);
  stopDrive();
  Serial.begin(115200);
  Wire.begin();
  Wire.setWireTimeout(3000,true);
  if(!writeReg(0x6B,1)) return;
  delay(150);
  if(!writeReg(0x1A,3)||!writeReg(0x1B,0)||!writeReg(0x1C,0)) return;
  for(int i=0;i<400;i++){
    float g;
    if(!sample(angle,g)||fabs(angle)>5||fabs(g)>8) return;
    bias+=g/400;
    delay(5);
  }
  ready=true;
  Serial.println("Ready. Hold D12 low and send a to arm.");
  lastTick=micros();
}

void loop(){
  if(!ready) return;
  unsigned long now=micros(), elapsed=now-lastTick;
  if(elapsed<5000) return;
  lastTick=now;
  float tilt,g;
  if(elapsed>15000 || !sample(tilt,g)){
    stopDrive();
    ready=false;
    Serial.println("Timing or sensor fault. Reset required.");
    return;
  }
  float dt=elapsed*1e-6f;
  g-=bias;
  angle=.98f*(angle+g*dt)+.02f*tilt;
  int key=Serial.read();
  if(digitalRead(12)!=LOW || key=='s' || fabs(angle)>=35){
    stopDrive();
    return;
  }
  if(key=='a' && fabs(angle)<4 && fabs(g)<5) armed=true;
  if(!armed) return;
  float raw=18*angle+2*integral+2.8f*g;
  if(fabs(raw)<255 || raw*angle<0){
    integral+=angle*dt;
    integral=constrain(integral,-20,20);
  }
  int pwm=constrain((int)raw,-255,255);
  digitalWrite(7,pwm>=0);
  digitalWrite(8,pwm<0);
  digitalWrite(9,pwm<0);
  digitalWrite(10,pwm>=0);
  analogWrite(5,abs(pwm));
  analogWrite(6,abs(pwm));
  digitalWrite(standby,HIGH);
}
