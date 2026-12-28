from model import run, recovery


def test_recovery():
    f = run()
    assert len(f) == 1601 and 0 < recovery(f) < 1
    assert abs(f.tilt_deg.iloc[-1]) < 1


def test_open_loop():
    f = run(enabled=False)
    assert f.fallen.iloc[-1] and f.seconds.iloc[-1] < 1
    assert (f.pwm == 0).all()


def test_limits():
    f = run(start=30, kp=45)
    assert f.pwm.abs().max() == 255
    failed = run(start=30, kp=1, kd=0)
    assert failed.fallen.iloc[-1] and failed.pwm.iloc[-1] == 0


def test_symmetry():
    a = run(noise=0)
    b = run(start=-8, push=-80, noise=0)
    assert (a.tilt_deg + b.tilt_deg).abs().max() < 1e-8


def test_dashboard():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file("app.py").run(timeout=15)
    assert not app.exception
    app.toggle[0].set_value(False).run()
    assert not app.exception and app.warning
