import streamlit as st
from model import run, recovery

st.set_page_config(page_title="Balance Lab", layout="wide")
st.caption("CONTROL SYSTEMS   /   TWO-WHEEL ROBOT   /   SIMULATION")
st.title("Balance Lab")
with st.sidebar:
    st.header("Experiment")
    enabled = st.toggle("PID enabled", True)
    start = st.slider("Initial tilt (°)", -30, 30, 8)
    push = st.slider("Push at 3 s (°/s)", -150, 150, 80)
    noise = st.slider("Sensor noise scale", 0., 3., .3)
    st.header("PID gains")
    kp = st.slider("Proportional", 0., 45., 18.)
    ki = st.slider("Integral", 0., 12., 2.)
    kd = st.slider("Derivative", 0., 8., 2.8)
    st.caption("Try disabling PID, then compare how long the robot stays upright.")
f = run(start, push, kp, ki, kd, noise, enabled)
delay = recovery(f)
a,b,c = st.columns(3)
a.metric("35° cutoff" if f.fallen.any() else "Upright through", f"{f.seconds.iloc[-1]:.3f} s")
b.metric("Recovery to ±1°", "Unsettled" if delay is None else f"{delay:.3f} s")
c.metric("Final displacement", f"{f.travel_m.iloc[-1]:+.2f} m")
if f.fallen.any():
    st.warning("Tilt cutoff reached. Simulation stopped and motor output set to zero.")
st.subheader("Tilt and sensor estimate (°)")
st.line_chart(f, x="seconds", y=["tilt_deg","estimate_deg"], color=["#0e937c","#ed9039"], height=245)
left,right = st.columns([1,2])
with right:
    st.subheader("Motor command (signed PWM)")
    st.line_chart(f,x="seconds",y="pwm",color="#5878d3",height=210)
with left:
    st.subheader("Inspect posture")
    t = st.slider("Time (seconds)",0.,float(f.seconds.iloc[-1]),min(3.05,float(f.seconds.iloc[-1])),.005,format="%.3f")
    row = f.iloc[round(t/.005)]
    st.markdown(f'''<svg viewBox="0 0 300 178" width="100%" xmlns="http://www.w3.org/2000/svg">
    <rect width="300" height="178" rx="14" fill="#102239"/>
    <path d="M30 154H270M150 10V154" stroke="#88a5ba" stroke-dasharray="4 4"/>
    <g transform="rotate({row.tilt_deg} 150 130)">
    <rect x="130" y="26" width="40" height="104" rx="7" fill="#5ad8be"/>
    <rect x="136" y="36" width="28" height="28" rx="4" fill="#193851"/></g>
    <circle cx="150" cy="130" r="23" fill="#172b47" stroke="#dce7fa" stroke-width="4"/>
    <circle cx="150" cy="130" r="7" fill="#ed9039"/></svg>''',unsafe_allow_html=True)
    st.caption(f"Tilt {row.tilt_deg:+.2f}°  ·  Travel {row.travel_m:+.2f} m")
st.download_button("Download samples (CSV)",f.to_csv(index=False),"balance.csv","text/csv")
st.caption("The push changes angular velocity instantly. Recovery requires staying within ±1° through the end for at least 0.5 s. Angle control allows drift.")
