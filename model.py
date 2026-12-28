"""Planar wheeled inverted pendulum. SI units except where named."""
from math import sin, cos, radians, degrees
from random import Random
import pandas as pd

DT = .005


def clip(x, bound):
    return max(-bound, min(bound, x))


def run(start=8, push=80, kp=18., ki=2., kd=2.8, noise=.3, enabled=True):
    # x is axle travel. Positive tilt is forward. u is normalized wheel effort.
    theta, rate, x, speed = radians(start), 0., 0., 0.
    estimate, integral, effort = start, 0., 0.
    rng = Random(42)
    rows = []
    for i in range(1601):
        t = i * DT
        if i == 600:
            rate += radians(push)
        gyro = degrees(rate) + rng.gauss(0, noise)
        accel = degrees(theta) + rng.gauss(0, noise)
        estimate = .98 * (estimate + DT * gyro) + .02 * accel
        raw = kp * estimate + ki * integral + kd * gyro
        if abs(raw) < 255 or raw * estimate < 0:
            integral = clip(integral + estimate * DT, 20)
        command = clip(raw, 255) if enabled else 0.
        fallen = abs(degrees(theta)) >= 35 or abs(estimate) >= 35
        rows.append((t, degrees(theta), estimate, 0 if fallen else command, x, fallen))
        if fallen or i == 1600:
            break
        # First order motor lag, viscous drag and speed-dependent force.
        effort += DT / .025 * (command / 255 - effort)
        force = 5 * effort - .18 * speed
        body, base, length = .32, .25, .12
        total = body + base
        a = (force + body * length * rate**2 * sin(theta)) / total
        angular = (9.81*sin(theta) - a*cos(theta)) / (
            length * (4/3 - body*cos(theta)**2 / total))
        linear = a - body * length * angular * cos(theta) / total
        rate += DT * angular
        speed += DT * linear
        theta += DT * rate
        x += DT * speed
    return pd.DataFrame(rows, columns=['seconds','tilt_deg','estimate_deg','pwm','travel_m','fallen'])


def recovery(frame):
    """Last excursion outside +/- 1 degree after the impulse, with 0.5 s dwell."""
    if frame.fallen.any():
        return None
    outside = frame[(frame.seconds >= 3) & (frame.tilt_deg.abs() > 1)]
    delay = 0 if outside.empty else outside.seconds.iloc[-1] + DT - 3
    return delay if delay <= 4.5 else None
