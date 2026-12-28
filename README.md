# Balance Lab | Two-wheel self-balancing robot

Explore why a two-wheel robot falls, how a PID loop recovers from a push, and why balancing alone allows wheel drift. The Python dashboard runs independently of the Arduino prototype.

## Windows quick start

Extract the folder. Install Python 3.12 with the Python launcher, then double-click Start.bat. The first installation needs internet. If no tab appears, open the local URL printed in the console. Ctrl+C stops the server.

Manual alternative from PowerShell in the project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Reproduce the experiment

1. Start with 8° lean, noise scale 0.3 and gains 18, 2, 2.8. The model receives an 80°/s angular velocity impulse at 3 s. Inspect posture near 3.05 s and export the trace.
2. Disable PID. The model crosses the 35° stop threshold at 0.225 s, before the impulse.
3. Re-enable PID. With the default seed, the model remains upright for 8 s and returns within ±1° in 0.065 s after the impulse. It travels about 3.60 m. A speed or position loop would be needed to prevent drift.
4. Reduce derivative gain and compare overshoot, saturation and recovery. Each change repeats the same noise sequence.

## Implementation

model.py integrates a nonlinear cart and uniform inverted rod with semi-implicit Euler steps at 200 Hz. Assumptions include a 0.25 kg base, 0.32 kg body, 0.12 m axle-to-centre distance, 5 N peak drive force, 25 ms motor lag and 0.18 N per m/s drag. A complementary filter combines integrated gyro rate (98%) with noisy simulated tilt (2%). Noise scale sets the Gaussian standard deviation in degrees and degrees per second respectively. The derivative term uses gyro rate. Conditional integration and a bounded integral reduce windup. Positive lean commands forward wheel motion.

The posture graphic follows the axle. CSV includes signed PWM, travel, tilt, estimate and cutoff. Simulation omits wheel slip, backlash, accelerometer contamination from translation, battery sag and actual sensor latency. Results are illustrative. test_model.py covers recovery, free fall, actuator limits and cutoff, symmetry and Streamlit interaction.

## Optional Arduino prototype

Balance/Balance.ino targets an Uno with a Wire implementation supporting setWireTimeout, MPU6050 and TB6612FNG. It has only passed a host C++ syntax check with stub interfaces. Board compilation, wiring, sensor polarity, gains and motor response require bench validation. No physical performance is claimed.

| Uno | Connection |
|---|---|
| A4 / A5 | SDA / SCL on compatible IMU breakout, address 0x68 |
| D4 | STBY |
| D5 / D6 | PWMA / PWMB |
| D7 / D8 | AIN1 / AIN2 |
| D9 / D10 | BIN1 / BIN2 |
| D12 | Normally open hold-to-enable button to GND |

Use a common ground, compatible logic levels and a separate rated motor supply at VM. Never power motors from Uno GPIO. Mount X forward, Z up. Immobilize the chassis with wheels clear for bench checks. Start upright and stationary for calibration. At 115200 baud hold the button and send lowercase a after Ready. Release to disable or send s. Verify both wheels turn toward the lean before any supported balance trials. Disconnect motor power before changing wiring. Sensor or timing faults require reset. These controls are software only. The dashboard does not communicate with the board.
