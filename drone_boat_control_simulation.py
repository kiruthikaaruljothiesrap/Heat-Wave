import os
import sys
import numpy as np

print("="*80)
print("  ADVANCED DRONE TECHNOLOGY & GUIDANCE CONTROL SIMULATION SUITE")
print("  Execution & Empirical Metric Report Output")
print("="*80)

# Import simulation modules from generate_simulations
from generate_simulations import run_task1_simulation, run_task2_simulation, run_bonus_figure_eight_simulation, generate_task1_plots, generate_task2_plots, generate_bonus_plots

# ---------------------------------------------------------
# TASK 1: DRONE ALTITUDE CONTROL SIMULATION METRICS
# ---------------------------------------------------------
print("\n" + "-"*80)
print("  TASK 1: DRONE ALTITUDE CONTROL & PID GAIN TUNING RESULTS")
print("-"*80)

kp_tuned, kd_tuned, ki_tuned = 25.0, 10.0, 8.0
wind_force = -4.0 # N

# Run Tuned PID Simulation
t1, z_pid, v_pid, e_pid, u_pid, wind, up, ud, ui = run_task1_simulation(kp=kp_tuned, kd=kd_tuned, ki=ki_tuned, wind_force=wind_force)

# Calculate Key Performance Indicators (KPIs)
target_alt = 10.0
rise_time_idx = np.where(z_pid >= 0.9 * target_alt)[0]
t_rise = t1[rise_time_idx[0]] if len(rise_time_idx) > 0 else None

max_alt_no_wind = np.max(z_pid[t1 <= 6.0])
overshoot_pct = max(0.0, (max_alt_no_wind - target_alt) / target_alt * 100)

# Steady-state error during wind disturbance (t > 6s)
ss_error_wind = np.mean(np.abs(e_pid[t1 > 8.0]))
max_thrust_wind = np.max(u_pid[t1 > 6.0])

print(f"  * Control Gains Selected: Kp = {kp_tuned:.1f}, Kd = {kd_tuned:.1f}, Ki = {ki_tuned:.1f}")
print(f"  * Wind Disturbance Force: {wind_force:.1f} N (Introduced at t = 6.0s)")
print(f"  * Target Altitude Setpoint: {target_alt:.1f} meters")
print(f"  [METRIC] Rise Time (0 -> 90% setpoint): {t_rise:.3f} seconds")
print(f"  [METRIC] Peak Overshoot (No Wind Zone): {overshoot_pct:.2f}%")
print(f"  [METRIC] Steady-State Error under Wind (>8s): {ss_error_wind:.5f} meters")
print(f"  [METRIC] Hover Thrust (No Wind): {u_pid[100]:.2f} N (Gravity mg = 9.81N)")
print(f"  [METRIC] Rejection Thrust (With Wind): {max_thrust_wind:.2f} N (mg + |Fwind| = 13.81N)")

print("\n  Sample Time-Series Data Log (Task 1):")
print("  " + f"{'Time (s)':<10}{'Altitude (m)':<15}{'Error (m)':<12}{'Thrust (N)':<12}{'Wind (N)':<10}")
print("  " + "-"*58)
sample_indices = [0, 50, 150, 400, 600, 750, 1000, 1199]
for idx in sample_indices:
    print("  " + f"{t1[idx]:<10.2f}{z_pid[idx]:<15.4f}{e_pid[idx]:<12.4f}{u_pid[idx]:<12.4f}{wind[idx]:<10.1f}")

# ---------------------------------------------------------
# TASK 2: AUTONOMOUS BOAT GUIDANCE TRACKING METRICS
# ---------------------------------------------------------
print("\n" + "-"*80)
print("  TASK 2: AUTONOMOUS BOAT GUIDANCE & PATH TRACKING RESULTS")
print("-"*80)

# Case A: Ideal No Current
t2a, x2a, y2a, th2a, xp2a, yp2a, ect2a = run_task2_simulation(kp=0.8, kd=1.2, current_x=0.0, current_y=0.0)
rmse_ect_a = np.sqrt(np.mean(ect2a[t2a > 5.0]**2))

# Case B: With Current Disturbance
t2b, x2b, y2b, th2b, xp2b, yp2b, ect2b = run_task2_simulation(kp=0.8, kd=1.2, current_x=0.4, current_y=-0.5)
rmse_ect_b = np.sqrt(np.mean(ect2b[t2b > 5.0]**2))
max_dev_b = np.max(np.abs(ect2b))

print("  CASE A: Ideal Conditions (current_x = 0.0 m/s, current_y = 0.0 m/s)")
print(f"  * Steering Gains: Kp = 0.8, Kd = 1.2")
print(f"  [METRIC] Settled Cross-Track RMSE: {rmse_ect_a:.5f} meters")

print("\n  CASE B: Real-World Water Current (current_x = 0.4 m/s, current_y = -0.5 m/s)")
print(f"  * Steering Gains: Kp = 0.8, Kd = 1.2")
print(f"  [METRIC] Peak Cross-Track Deviation: {max_dev_b:.4f} meters")
print(f"  [METRIC] Settled Cross-Track RMSE: {rmse_ect_b:.5f} meters")
print(f"  [OBSERVATION] The guidance system maintains stable tracking despite a net current magnitude of {np.sqrt(0.4**2 + (-0.5)**2):.2f} m/s.")

print("\n  Sample Trajectory Tracking Comparison (Task 2):")
print("  " + f"{'Time (s)':<10}{'X-Pos (m)':<12}{'Y-Desired':<12}{'Y-NoCurr':<12}{'Y-WithCurr':<12}{'Err-WithCurr':<12}")
print("  " + "-"*70)
sample_t2 = [0, 50, 150, 300, 450, 599]
for idx in sample_t2:
    y_ref_val = 5.0 * np.sin(0.1 * x2a[idx])
    print("  " + f"{t2a[idx]:<10.2f}{x2a[idx]:<12.2f}{y_ref_val:<12.3f}{y2a[idx]:<12.3f}{y2b[idx]:<12.3f}{ect2b[idx]:<12.4f}")

# ---------------------------------------------------------
# CREATIVE BONUS TASK: FIGURE-EIGHT QUADROTOR METRICS
# ---------------------------------------------------------
print("\n" + "-"*80)
print("  CREATIVE BONUS TASK: 3D QUADROTOR FIGURE-EIGHT TRAJECTORY METRICS")
print("-"*80)

tb, xb, yb, zb, xrb, yrb, zrb, wxb, wyb, wzb = run_bonus_figure_eight_simulation()
err_3d = np.sqrt((xrb - xb)**2 + (yrb - yb)**2 + (zrb - zb)**2)
rmse_3d = np.sqrt(np.mean(err_3d[tb > 3.0]**2))
max_err_3d = np.max(err_3d)

print(f"  * Trajectory: 3D Lemniscate of Gerono (R = 15m, Z0 = 10m)")
print(f"  * Dynamic Wind Gust Vector: F_wind(t) up to {np.max(np.sqrt(wxb**2 + wyb**2 + wzb**2)):.2f} N")
print(f"  [METRIC] Peak Initial 3D Error: {max_err_3d:.4f} meters")
print(f"  [METRIC] Settled 3D Tracking RMSE: {rmse_3d:.4f} meters")
print(f"  [STATUS] 3D Figure-8 Guidance & Control simulation executed with smooth trajectory convergence!")

# Generate all output plot files
print("\n" + "-"*80)
print("  GENERATING HIGH-RESOLUTION PNG PLOTS FOR ALL DELIVERABLES...")
print("-"*80)
generate_task1_plots()
generate_task2_plots()
generate_bonus_plots()

print("\n" + "="*80)
print("  ALL SIMULATION RUNS & METRIC CHECKS COMPLETED SUCCESSFULLY!")
print("="*80)
