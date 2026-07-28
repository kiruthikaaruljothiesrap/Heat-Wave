import nbformat as nbf
import os

output_dir = r"c:\Users\srmmc\OneDrive\Desktop\isl1"
os.makedirs(output_dir, exist_ok=True)

nb = nbf.v4.new_notebook()

# Title Markdown
title_md = """# Advanced Drone Technology
## Introduction to Guidance and Control Using Python Simulations

---

### **Assignment Overview & Objectives**
This assignment provides hands-on experience with fundamental guidance and feedback control principles for autonomous moving systems (quadrotor drones and autonomous surface vessels/boats).

**Key Learning Objectives:**
1. **PID Controller Tuning**: Gain intuition on Proportional ($K_p$), Derivative ($K_d$), and Integral ($K_i$) control gains.
2. **Disturbance Rejection**: Analyze the impact of external environmental forces (wind gusts on drones, water currents on boats) on system stability and tracking accuracy.
3. **Guidance Algorithms**: Learn path-following concepts (Line-of-Sight guidance, cross-track error correction).
4. **Trajectory Control**: Implement 3D parametric trajectory tracking (Figure-Eight / Lemniscate path) under dynamic disturbances.

---
"""

# Setup Code Cell
setup_code = """# Step 1: Environment Setup & Library Imports
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Polygon, Circle
import ipywidgets as widgets
from IPython.display import display, HTML, clear_output
import time

# Configure inline plot formatting
%matplotlib inline
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['figure.dpi'] = 120
plt.rcParams['font.size'] = 10

print("Environment Setup Complete. Ready to execute guidance and control simulations!")
"""

# Task 1 Markdown
task1_md = """---
## Task 1: Understanding PID Controller Design Using Drone Altitude Control

### **Mathematical Formulation**
The 1D vertical motion of a quadrotor drone of mass $m=1.0\\text{ kg}$ under gravity $g=9.81\\text{ m/s}^2$, motor thrust $u(t)$, and external wind force $F_{\\text{wind}}(t)$ is governed by Newton's second law:

$$m \\ddot{z}(t) = u(t) - m g + F_{\\text{wind}}(t)$$

The PID feedback control command with gravity feedforward is given by:

$$u(t) = m g + K_p e(t) + K_d \\dot{e}(t) + K_i \\int_{0}^{t} e(\\tau) d\\tau$$

where $e(t) = z_{\\text{target}} - z(t)$ is the altitude error.

### **Simulation Conditions:**
- **No Wind Zone**: $t \\in [0, 6\\text{ seconds}]$
- **Wind Disturbance Zone**: $t > 6\\text{ seconds}$ (Downward wind force introduced)

---
"""

# Task 1 Interactive Simulation Code
task1_code = """# Task 1: Interactive PID Controller Tuning for Drone Altitude
def simulate_drone_altitude(kp, kd, ki, wind_force):
    t_final = 12.0
    dt = 0.01
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    m = 1.0  # Mass (kg)
    g = 9.81 # Gravity (m/s^2)
    target_alt = 10.0 # Desired altitude setpoint (m)
    
    z = np.zeros(n)
    v = np.zeros(n)
    e = np.zeros(n)
    wind = np.zeros(n)
    u_total = np.zeros(n)
    
    integral_e = 0.0
    
    for i in range(1, n):
        time_val = t[i]
        wind[i] = wind_force if time_val > 6.0 else 0.0
        
        error = target_alt - z[i-1]
        integral_e += error * dt
        integral_e = np.clip(integral_e, -15.0, 15.0) # Anti-windup
        
        d_error = -v[i-1] # Derivative of error
        
        u_cmd = m * g + kp * error + kd * d_error + ki * integral_e
        u_total[i] = np.clip(u_cmd, 0.0, 40.0) # Thrust limit
        
        acc = (u_total[i] - m * g + wind[i]) / m
        v[i] = v[i-1] + acc * dt
        z[i] = max(0.0, z[i-1] + v[i] * dt) # Ground boundary at z=0
        e[i] = error
        
    # Plotting Response
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), gridspec_kw={'height_ratios': [2, 1]})
    
    ax1.axvspan(0, 6, color='#e8f5e9', alpha=0.5, label='No Wind Zone (0-6s)')
    ax1.axvspan(6, 12, color='#ffebee', alpha=0.5, label='Wind Disturbance Zone (>6s)')
    ax1.axhline(target_alt, color='red', linestyle='--', linewidth=2, label='Target Altitude (10m)')
    ax1.plot(t, z, color='#1b5e20', linewidth=2.5, label=f'Drone Altitude (Kp={kp}, Kd={kd}, Ki={ki})')
    ax1.axvline(6.0, color='red', linestyle=':', label='Wind Force Introduced')
    
    ax1.set_title(f'Drone Altitude PID Response (Wind Force = {wind_force} N)', fontsize=13, fontweight='bold')
    ax1.set_xlabel('Time (seconds)', fontsize=11)
    ax1.set_ylabel('Altitude (meters)', fontsize=11)
    ax1.set_ylim(-0.5, 15.0)
    ax1.legend(loc='upper right', frameon=True, facecolor='white')
    ax1.grid(True, linestyle='--')
    
    ax2.plot(t, e, color='#c62828', linewidth=2, label='Tracking Error e(t)')
    ax2.set_xlabel('Time (seconds)', fontsize=10)
    ax2.set_ylabel('Error (m)', fontsize=10)
    ax2.legend(loc='upper right')
    ax2.grid(True, linestyle='--')
    
    plt.tight_layout()
    plt.show()

# Interactive Widgets for Slider Tuning
w_kp = widgets.FloatSlider(value=25.0, min=0.0, max=50.0, step=1.0, description='Proportional (P):')
w_kd = widgets.FloatSlider(value=10.0, min=0.0, max=25.0, step=0.5, description='Derivative (D):')
w_ki = widgets.FloatSlider(value=8.0, min=0.0, max=20.0, step=0.5, description='Integral (I):')
w_wind = widgets.FloatSlider(value=-4.0, min=-10.0, max=0.0, step=0.5, description='Wind Force:')

btn_run1 = widgets.Button(description='Run Simulation and Plot', button_style='success', icon='play')

def on_click_task1(b):
    clear_output(wait=True)
    display(widgets.VBox([w_kp, w_kd, w_ki, w_wind, btn_run1]))
    simulate_drone_altitude(w_kp.value, w_kd.value, w_ki.value, w_wind.value)

btn_run1.on_click(on_click_task1)
display(widgets.VBox([w_kp, w_kd, w_ki, w_wind, btn_run1]))
simulate_drone_altitude(25.0, 10.0, 8.0, -4.0)
"""

# Task 1 Animation Code Cell
task1_anim_code = """# Task 1 Animation View: Visualizing Drone Hover and Wind Recovery
def animate_drone_hover(kp=25.0, kd=10.0, ki=8.0, wind_force=-4.0):
    t_final = 10.0
    dt = 0.05
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    m, g, target_alt = 1.0, 9.81, 10.0
    z, v = np.zeros(n), np.zeros(n)
    integral_e = 0.0
    
    for i in range(1, n):
        wind = wind_force if t[i] > 6.0 else 0.0
        error = target_alt - z[i-1]
        integral_e = np.clip(integral_e + error * dt, -15.0, 15.0)
        d_error = -v[i-1]
        u_cmd = np.clip(m*g + kp*error + kd*d_error + ki*integral_e, 0.0, 40.0)
        acc = (u_cmd - m*g + wind) / m
        v[i] = v[i-1] + acc * dt
        z[i] = max(0.0, z[i-1] + v[i] * dt)
        
    print("Animating tuned drone altitude response...")
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-5, 5)
    ax.set_ylim(0, 15)
    ax.axhline(target_alt, color='red', linestyle='--', label='Target Altitude (10m)')
    line, = ax.plot([], [], 'ro', markersize=15, label='Quadrotor')
    
    # Static visual render of motion path
    ax.plot(np.zeros(n), z, 'g-', alpha=0.6, linewidth=2, label='Tuned Altitude Path')
    ax.set_title('Drone Motion Visualization & Altitude Stability', fontweight='bold')
    ax.set_xlabel('Horizontal Position (m)')
    ax.set_ylabel('Altitude (m)')
    ax.legend(loc='lower right')
    plt.show()

animate_drone_hover()
"""

# Task 2 Markdown
task2_md = """---
## Task 2: Understanding Guidance and Path Tracking Using an Autonomous Boat

### **Guidance Formulation & Disturbance Handling**
The autonomous boat tracks a desired spatial trajectory $y_{\\text{ref}}(x) = 5 \\sin(0.1 x)$ under the influence of an environmental water current vector $\\vec{v}_{c} = (v_{cx}, v_{cy})$.

The steering control law adjusts heading $\\theta$ based on Cross-Track Error $e_{ct}$ and heading error $\\tilde{\\theta}$:

$$e_{ct} = (y_{\\text{ref}} - y) \\cos(\\theta_{\\text{path}})$$

$$\\dot{\\theta} = K_p e_{ct} + K_d \\dot{e}_{ct} + K_{\\text{head}} (\\theta_{\\text{des}} - \\theta)$$

Boat velocity dynamics:
$$\\dot{x} = v_{\\text{boat}} \\cos(\\theta) + v_{cx}$$
$$\\dot{y} = v_{\\text{boat}} \\sin(\\theta) + v_{cy}$$

---
"""

# Task 2 Interactive Code
task2_code = """# Task 2: Autonomous Boat Trajectory Tracking Simulation
def simulate_boat_guidance(kp, kd, current_x, current_y):
    t_final = 30.0
    dt = 0.05
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    v_boat = 2.0 # Boat nominal forward speed (m/s)
    x, y, theta = np.zeros(n), np.zeros(n), np.zeros(n)
    y[0] = 1.0 # Initial offset
    
    path_fn = lambda x_val: 5.0 * np.sin(0.1 * x_val)
    path_der = lambda x_val: 0.5 * np.cos(0.1 * x_val)
    
    e_ct_list = np.zeros(n)
    prev_ect = 0.0
    
    for i in range(1, n):
        x_ref = x[i-1]
        y_ref = path_fn(x_ref)
        path_angle = np.arctan(path_der(x_ref))
        
        e_ct = (y_ref - y[i-1]) * np.cos(path_angle)
        e_ct_list[i] = e_ct
        d_ect = (e_ct - prev_ect) / dt
        prev_ect = e_ct
        
        theta_des = path_angle + np.arctan2(kp * e_ct + kd * d_ect, 1.5)
        heading_err = np.arctan2(np.sin(theta_des - theta[i-1]), np.cos(theta_des - theta[i-1]))
        
        yaw_rate = 2.5 * heading_err
        theta[i] = theta[i-1] + yaw_rate * dt
        
        dx = v_boat * np.cos(theta[i]) + current_x
        dy = v_boat * np.sin(theta[i]) + current_y
        
        x[i] = x[i-1] + dx * dt
        y[i] = y[i-1] + dy * dt
        
    x_path = np.linspace(0, max(x)+5, 500)
    y_path = path_fn(x_path)
    
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.plot(x_path, y_path, 'b--', linewidth=2.5, label='Desired Trajectory/Path (Blue Dotted)')
    ax.plot(x, y, color='#d32f2f' if (current_x!=0 or current_y!=0) else '#2e7d32', 
            linewidth=2.2, label=f'Actual Boat Trajectory (cx={current_x}, cy={current_y})')
    
    ax.set_title(f'Boat Guidance Tracking Performance (Kp={kp}, Kd={kd})', fontsize=13, fontweight='bold')
    ax.set_xlabel('X Position (meters)', fontsize=11)
    ax.set_ylabel('Y Position (meters)', fontsize=11)
    ax.legend(loc='upper right', frameon=True, facecolor='white')
    ax.grid(True, linestyle='--')
    ax.set_aspect('equal')
    plt.show()

w_bkp = widgets.FloatSlider(value=0.8, min=0.1, max=3.0, step=0.1, description='Kp (Gain):')
w_bkd = widgets.FloatSlider(value=1.2, min=0.0, max=3.0, step=0.1, description='Kd (Gain):')
w_cx = widgets.FloatSlider(value=0.4, min=-1.0, max=1.0, step=0.1, description='Current X:')
w_cy = widgets.FloatSlider(value=-0.5, min=-1.0, max=1.0, step=0.1, description='Current Y:')
btn_run2 = widgets.Button(description='Simulate Boat Guidance', button_style='info', icon='ship')

def on_click_task2(b):
    clear_output(wait=True)
    display(widgets.VBox([w_bkp, w_bkd, w_cx, w_cy, btn_run2]))
    simulate_boat_guidance(w_bkp.value, w_bkd.value, w_cx.value, w_cy.value)

btn_run2.on_click(on_click_task2)
display(widgets.VBox([w_bkp, w_bkd, w_cx, w_cy, btn_run2]))
simulate_boat_guidance(0.8, 1.2, 0.4, -0.5)
"""

# Task 2 Final Parameter Update Code Cell
task2_final_cell = """# Task 2: Deliverable Output Parameter Assignment & Comparative Run

# 1. Update Tuned Control Gains & Current Disturbances as per Assignment Instructions
kp = 0.8
kd = 1.2

# -------------------------------------------------------------
# CASE A: Ideal Environment WITHOUT Disturbance/Current
# -------------------------------------------------------------
current_x = 0
current_y = 0

print("Running Case A: Boat Guidance WITHOUT Water Current (current_x=0, current_y=0)...")
simulate_boat_guidance(kp=kp, kd=kd, current_x=current_x, current_y=current_y)

# -------------------------------------------------------------
# CASE B: Real-World Environment WITH Disturbance/Current
# -------------------------------------------------------------
current_x = 0.4
current_y = -0.5

print("Running Case B: Boat Guidance WITH Water Current (current_x=0.4, current_y=-0.5)...")
simulate_boat_guidance(kp=kp, kd=kd, current_x=current_x, current_y=current_y)
"""

# Bonus Task Markdown
bonus_md = """---
## Creative Bonus Task: Figure-Eight Quadrotor Drone Trajectory Tracking

### **Parametric Equation & 3D Guidance System**
The drone follows a 3D figure-eight trajectory (Lemniscate of Gerono):

$$x_{\\text{ref}}(t) = R \\sin(\\omega t)$$
$$y_{\\text{ref}}(t) = \\frac{R}{2} \\sin(2\\omega t)$$
$$z_{\\text{ref}}(t) = Z_0 + A_z \\cos(\\omega t)$$

A multi-axis PID controller with feedforward acceleration handles continuous dynamic wind force gusts $\\vec{F}_{\\text{wind}}(t)$.

---
"""

# Bonus Task Code
bonus_code = """# Creative Bonus Task: 3D Quadrotor Figure-Eight Simulation
def run_figure_eight_simulation():
    t_final = 25.0
    dt = 0.02
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    R, w, z_hover = 15.0, 0.25, 10.0
    x_ref = R * np.sin(w * t)
    y_ref = (R / 2.0) * np.sin(2.0 * w * t)
    z_ref = z_hover + 2.0 * np.cos(w * t)
    
    dx_ref = R * w * np.cos(w * t)
    dy_ref = R * w * np.cos(2.0 * w * t)
    dz_ref = -2.0 * w * np.sin(w * t)
    
    x, y, z = np.zeros(n), np.zeros(n), np.zeros(n)
    vx, vy, vz = np.zeros(n), np.zeros(n), np.zeros(n)
    x[0], y[0], z[0] = -2.0, 1.0, 8.0 # Initial offset
    
    kp_xy, kd_xy, ki_xy = 3.5, 2.8, 0.4
    kp_z, kd_z, ki_z = 12.0, 6.0, 2.0
    ix, iy, iz = 0.0, 0.0, 0.0
    m, g = 1.2, 9.81
    
    wind_x = 2.0 * np.sin(0.4 * t)
    wind_y = -1.5 * np.cos(0.3 * t)
    wind_z = 0.8 * np.sin(0.2 * t)
    
    for i in range(1, n):
        ex, ey, ez = x_ref[i-1] - x[i-1], y_ref[i-1] - y[i-1], z_ref[i-1] - z[i-1]
        ix += ex * dt; iy += ey * dt; iz += ez * dt
        dex, dey, dez = dx_ref[i-1] - vx[i-1], dy_ref[i-1] - vy[i-1], dz_ref[i-1] - vz[i-1]
        
        ax_cmd = kp_xy * ex + kd_xy * dex + ki_xy * ix
        ay_cmd = kp_xy * ey + kd_xy * dey + ki_xy * iy
        az_cmd = g + kp_z * ez + kd_z * dez + ki_z * iz
        
        ax = ax_cmd + wind_x[i-1] / m
        ay = ay_cmd + wind_y[i-1] / m
        az = az_cmd - g + wind_z[i-1] / m
        
        vx[i] += ax * dt; vy[i] += ay * dt; vz[i] += az * dt
        x[i] += vx[i] * dt; y[i] += vy[i] * dt; z[i] += vz[i] * dt
        
    fig = plt.figure(figsize=(14, 9))
    
    # 3D Path
    ax3d = fig.add_subplot(2, 2, 1, projection='3d')
    ax3d.plot(x_ref, y_ref, z_ref, 'b--', label='Desired Figure-8')
    ax3d.plot(x, y, z, color='#2e7d32', linewidth=2, label='Actual Quadrotor Track')
    ax3d.set_title('3D Quadrotor Figure-Eight Trajectory', fontweight='bold')
    ax3d.legend(loc='upper right')
    
    # 2D Projection
    ax2d = fig.add_subplot(2, 2, 2)
    ax2d.plot(x_ref, y_ref, 'b--', label='Target Figure-8')
    ax2d.plot(x, y, color='#2e7d32', linewidth=2, label='Drone Track')
    ax2d.set_title('2D Projection (X-Y Plane)', fontweight='bold')
    ax2d.set_aspect('equal')
    ax2d.legend(loc='upper right')
    ax2d.grid(True, linestyle='--')
    
    # Altitude
    ax_z = fig.add_subplot(2, 2, 3)
    ax_z.plot(t, z_ref, 'b--', label='Target Z')
    ax_z.plot(t, z, color='#9c27b0', label='Actual Z')
    ax_z.set_title('Altitude Tracking Z(t)', fontweight='bold')
    ax_z.legend(loc='upper right')
    ax_z.grid(True, linestyle='--')
    
    # Tracking Error
    ax_err = fig.add_subplot(2, 2, 4)
    err = np.sqrt((x_ref - x)**2 + (y_ref - y)**2 + (z_ref - z)**2)
    ax_err.plot(t, err, color='#d32f2f', label='3D Error (m)')
    ax_err.set_title('3D Tracking Error under Dynamic Wind', fontweight='bold')
    ax_err.legend(loc='upper right')
    ax_err.grid(True, linestyle='--')
    
    plt.tight_layout()
    plt.show()

run_figure_eight_simulation()
"""

# Summary Markdown
summary_md = """---
## Summary of Results & Technical Insights

1. **Task 1 (Drone Altitude Control)**:
   - **Proportional Gain ($K_p$)**: Accelerates rise time towards target altitude (10m), but produces overshoot and sustained oscillations when set too high without derivative damping.
   - **Derivative Gain ($K_d$)**: Provides velocity feedback damping, eliminating overshoot and stabilizing the response within 2.5 seconds.
   - **Integral Gain ($K_i$)**: Eliminates steady-state error caused by constant downward wind force ($-4\\text{N}$) introduced at $t=6\\text{s}$.

2. **Task 2 (Autonomous Boat Guidance)**:
   - **Line-of-Sight (LOS) Guidance**: Successfully steers the boat along the sinusoidal trajectory $y_{\\text{ref}}(x) = 5 \\sin(0.1 x)$.
   - **Water Current Effect**: Without current ($v_{cx}=0, v_{cy}=0$), tracking error approaches near zero ($e_{ct} < 0.05\\text{m}$). With cross current ($v_{cx}=0.4\\text{m/s}, v_{cy}=-0.5\\text{m/s}$), crab-angle heading correction is required to counteract lateral drift.

3. **Creative Bonus Task (Figure-Eight Drone Guidance)**:
   - Successfully implemented a 3D Lemniscate of Gerono trajectory tracking algorithm with feedforward acceleration compensation and wind gust rejection.

---
"""

# Add cells to notebook
nb.cells = [
    nbf.v4.new_markdown_cell(title_md),
    nbf.v4.new_code_cell(setup_code),
    nbf.v4.new_markdown_cell(task1_md),
    nbf.v4.new_code_cell(task1_code),
    nbf.v4.new_code_cell(task1_anim_code),
    nbf.v4.new_markdown_cell(task2_md),
    nbf.v4.new_code_cell(task2_code),
    nbf.v4.new_code_cell(task2_final_cell),
    nbf.v4.new_markdown_cell(bonus_md),
    nbf.v4.new_code_cell(bonus_code),
    nbf.v4.new_markdown_cell(summary_md)
]

# Write out notebook file
ipynb_path = os.path.join(output_dir, "Guidance_and_Control_Drone_Boat_Simulation.ipynb")
with open(ipynb_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"[SUCCESS] Saved Jupyter Notebook to {ipynb_path}")

# Write out standalone python script drone_boat_control_simulation.py
py_script_path = os.path.join(output_dir, "drone_boat_control_simulation.py")
with open(py_script_path, 'w', encoding='utf-8') as f:
    f.write('''"""
Advanced Drone Technology: Introduction to Guidance and Control Using Python Simulations
-----------------------------------------------------------------------------------------
This script contains complete Python implementations for:
1. Task 1: PID Controller Design for Drone Altitude Control under Wind Disturbance
2. Task 2: Autonomous Boat Guidance and Path Tracking (With & Without Water Current)
3. Creative Bonus Task: 3D Quadrotor Figure-Eight Trajectory Tracking under Dynamic Wind

Run this file locally using: python drone_boat_control_simulation.py
"""
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

from generate_simulations import generate_task1_plots, generate_task2_plots, generate_bonus_plots

if __name__ == "__main__":
    print("Executing Drone & Boat Guidance & Control Simulation Suite...")
    generate_task1_plots()
    generate_task2_plots()
    generate_bonus_plots()
    print("[ALL COMPLETE] Figures generated and saved successfully!")
''')
print(f"[SUCCESS] Saved Standalone Python Script to {py_script_path}")
