import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Polygon, Circle
import nbformat as nbf

# Ensure output directory
output_dir = r"c:\Users\srmmc\OneDrive\Desktop\isl1"
os.makedirs(output_dir, exist_ok=True)

# Set style for publication quality plots
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 1.0

# ==========================================
# TASK 1: DRONE ALTITUDE CONTROL SIMULATION
# ==========================================
def run_task1_simulation(kp, kd, ki, wind_force=-4.0, target_alt=10.0, t_final=12.0, dt=0.01):
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    m = 1.0  # Mass of drone (kg)
    g = 9.81 # Gravity (m/s^2)
    
    z = np.zeros(n)
    v = np.zeros(n)
    e = np.zeros(n)
    u_p = np.zeros(n)
    u_d = np.zeros(n)
    u_i = np.zeros(n)
    u_total = np.zeros(n)
    wind = np.zeros(n)
    
    integral_e = 0.0
    
    for i in range(1, n):
        time = t[i]
        # Wind disturbance introduces after 6.0s
        if time > 6.0:
            wind[i] = wind_force
        else:
            wind[i] = 0.0
            
        # Error calculation
        error = target_alt - z[i-1]
        integral_e += error * dt
        # Anti-windup
        integral_e = np.clip(integral_e, -15.0, 15.0)
        
        d_error = -v[i-1] # Derivative of error is -velocity (since target is constant)
        
        # PID Components
        u_p[i] = kp * error
        u_d[i] = kd * d_error
        u_i[i] = ki * integral_e
        
        # Total thrust (including gravity feedforward)
        u_cmd = m * g + u_p[i] + u_d[i] + u_i[i]
        u_total[i] = np.clip(u_cmd, 0.0, 40.0) # Motor thrust limits
        
        # Acceleration: m * a = Thrust - Gravity + Wind
        acc = (u_total[i] - m * g + wind[i]) / m
        
        # Euler integration
        v[i] = v[i-1] + acc * dt
        z[i] = max(0.0, z[i-1] + v[i] * dt) # Ground contact constraint at z=0
        e[i] = error
        
    return t, z, v, e, u_total, wind, u_p, u_d, u_i

def generate_task1_plots():
    # Simulate three scenarios to demonstrate PID tuning progression
    # 1. P-only (Under-tuned / Oscillatory & Steady State error)
    t, z_p, _, e_p, _, wind, _, _, _ = run_task1_simulation(kp=6.0, kd=0.0, ki=0.0)
    # 2. PD Controller (Good tracking 0-6s, but offset under wind >6s)
    _, z_pd, _, e_pd, _, _, _, _, _ = run_task1_simulation(kp=25.0, kd=8.0, ki=0.0)
    # 3. Fully Tuned PID Controller (Fast response, minimal overshoot, complete wind rejection)
    _, z_pid, v_pid, e_pid, u_pid, _, up, ud, ui = run_task1_simulation(kp=25.0, kd=10.0, ki=8.0)
    
    fig = plt.figure(figsize=(14, 10), dpi=300)
    gs = gridspec.GridSpec(3, 2, figure=fig, height_ratios=[1.2, 1, 1], hspace=0.35, wspace=0.25)
    
    # Main Altitude Response Comparison
    ax1 = fig.add_subplot(gs[0, :])
    ax1.axvspan(0, 6, color='#e8f5e9', alpha=0.6, label='No Wind Zone (0 - 6s)')
    ax1.axvspan(6, 12, color='#ffebee', alpha=0.6, label='Wind Disturbance Zone (> 6s)')
    ax1.axhline(10.0, color='#d32f2f', linestyle='--', linewidth=2.0, label='Desired Altitude (10m)')
    
    ax1.plot(t, z_p, color='#ff9800', linestyle='-.', linewidth=2.0, label='P-Only (Kp=6.0, Kd=0, Ki=0)')
    ax1.plot(t, z_pd, color='#2196f3', linestyle='--', linewidth=2.0, label='PD Control (Kp=25, Kd=8, Ki=0)')
    ax1.plot(t, z_pid, color='#2e7d32', linestyle='-', linewidth=2.5, label='Tuned PID (Kp=25, Kd=10, Ki=8)')
    
    ax1.axvline(6.0, color='#c62828', linestyle=':', linewidth=1.5)
    ax1.text(6.1, 1.5, 'Wind Force (-4N) Applied', color='#c62828', fontweight='bold', fontsize=11)
    
    ax1.set_title('Task 1: Drone Altitude Control & PID Controller Tuning Performance', fontsize=14, fontweight='bold', pad=12)
    ax1.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Altitude (meters)', fontsize=11, fontweight='bold')
    ax1.set_ylim(-0.5, 14.5)
    ax1.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9, fontsize=10)
    ax1.grid(True, linestyle='--', alpha=0.6)
    
    # PID Error Signals
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.axvspan(0, 6, color='#e8f5e9', alpha=0.4)
    ax2.axvspan(6, 12, color='#ffebee', alpha=0.4)
    ax2.plot(t, e_p, color='#ff9800', linestyle='-.', label='P Error')
    ax2.plot(t, e_pd, color='#2196f3', linestyle='--', label='PD Error')
    ax2.plot(t, e_pid, color='#2e7d32', linestyle='-', linewidth=2, label='Tuned PID Error')
    ax2.set_title('Tracking Error e(t) = Target - Altitude', fontsize=12, fontweight='bold')
    ax2.set_xlabel('Time (s)', fontsize=10)
    ax2.set_ylabel('Error (m)', fontsize=10)
    ax2.legend(loc='upper right', fontsize=9)
    ax2.grid(True, linestyle='--', alpha=0.6)
    
    # PID Control Components Breakdown
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(t, up, color='#e91e63', linestyle='--', label='P Term (Kp*e)')
    ax3.plot(t, ud, color='#00bcd4', linestyle='-.', label='D Term (Kd*de/dt)')
    ax3.plot(t, ui, color='#9c27b0', linestyle='-', label='I Term (Ki*∫e dt)')
    ax3.plot(t, u_pid - 9.81, color='#2e7d32', linestyle='-', linewidth=2, label='Net PID Control Effort')
    ax3.set_title('Tuned PID Control Effort Components', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Time (s)', fontsize=10)
    ax3.set_ylabel('Control Effort (N)', fontsize=10)
    ax3.legend(loc='upper right', fontsize=9)
    ax3.grid(True, linestyle='--', alpha=0.6)
    
    # Total Thrust & Disturbance
    ax4 = fig.add_subplot(gs[2, 0])
    ax4.plot(t, u_pid, color='#1565c0', linewidth=2, label='Total Motor Thrust (N)')
    ax4.axhline(9.81, color='#757575', linestyle=':', label='Hover Thrust (mg = 9.81N)')
    ax4.axhline(13.81, color='#d32f2f', linestyle=':', label='Wind Rejection Thrust (mg + |Fwind| = 13.81N)')
    ax4.set_title('Total Thrust Command u(t)', fontsize=12, fontweight='bold')
    ax4.set_xlabel('Time (s)', fontsize=10)
    ax4.set_ylabel('Thrust (N)', fontsize=10)
    ax4.legend(loc='lower right', fontsize=9)
    ax4.grid(True, linestyle='--', alpha=0.6)
    
    # Velocity Profile
    ax5 = fig.add_subplot(gs[2, 1])
    ax5.plot(t, v_pid, color='#00796b', linewidth=2, label='Vertical Velocity (m/s)')
    ax5.axhline(0, color='black', linestyle='--', alpha=0.5)
    ax5.set_title('Drone Vertical Velocity dz/dt', fontsize=12, fontweight='bold')
    ax5.set_xlabel('Time (s)', fontsize=10)
    ax5.set_ylabel('Velocity (m/s)', fontsize=10)
    ax5.legend(loc='upper right', fontsize=9)
    ax5.grid(True, linestyle='--', alpha=0.6)
    
    plot_path = os.path.join(output_dir, "task1_pid_tuning_result.png")
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[SUCCESS] Saved Task 1 Plot to {plot_path}")

# ==========================================
# TASK 2: AUTONOMOUS BOAT GUIDANCE SIMULATION
# ==========================================
def run_task2_simulation(kp=0.8, kd=1.2, current_x=0.0, current_y=0.0, t_final=30.0, dt=0.05):
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    v_boat = 2.0 # Forward propulsion speed (m/s)
    
    x = np.zeros(n)
    y = np.zeros(n)
    theta = np.zeros(n) # Boat heading angle
    
    # Initial conditions
    x[0] = 0.0
    y[0] = 1.0 # Slight initial offset
    theta[0] = 0.0
    
    # Target path parameters: Sine wave trajectory
    # y_ref = 5.0 * sin(0.1 * x)
    def path_fn(x_val):
        return 5.0 * np.sin(0.1 * x_val)
    
    def path_derivative(x_val):
        return 0.5 * np.cos(0.1 * x_val)
        
    e_ct_list = np.zeros(n)
    heading_err_list = np.zeros(n)
    
    prev_ect = 0.0
    
    for i in range(1, n):
        # Desired path point corresponding to current x
        x_ref = x[i-1]
        y_ref = path_fn(x_ref)
        path_angle = np.arctan(path_derivative(x_ref))
        
        # Cross-track error (perpendicular distance to path)
        # e_ct = (y - y_ref) * cos(path_angle) - (x - x_ref) * sin(path_angle)
        e_ct = (y_ref - y[i-1]) * np.cos(path_angle)
        e_ct_list[i] = e_ct
        
        # Derivative of cross-track error
        d_ect = (e_ct - prev_ect) / dt
        prev_ect = e_ct
        
        # Line of Sight (LOS) Guidance & Yaw rate control command
        # Desired heading to return to path
        theta_des = path_angle + np.arctan2(kp * e_ct + kd * d_ect, 1.5)
        
        heading_err = np.arctan2(np.sin(theta_des - theta[i-1]), np.cos(theta_des - theta[i-1]))
        heading_err_list[i] = heading_err
        
        yaw_rate = 2.5 * heading_err # Steering response
        
        # Update heading
        theta[i] = theta[i-1] + yaw_rate * dt
        
        # Kinematics with water current disturbance
        dx = v_boat * np.cos(theta[i]) + current_x
        dy = v_boat * np.sin(theta[i]) + current_y
        
        x[i] = x[i-1] + dx * dt
        y[i] = y[i-1] + dy * dt
        
    x_path = np.linspace(0, max(x)+5, 500)
    y_path = path_fn(x_path)
    
    return t, x, y, theta, x_path, y_path, e_ct_list

def generate_task2_plots():
    # 1. Without Disturbance (current_x = 0, current_y = 0)
    t1, x1, y1, th1, xp1, yp1, ect1 = run_task2_simulation(kp=0.8, kd=1.2, current_x=0.0, current_y=0.0)
    
    # 2. With Disturbance / Current (current_x = 0.4, current_y = -0.5)
    t2, x2, y2, th2, xp2, yp2, ect2 = run_task2_simulation(kp=0.8, kd=1.2, current_x=0.4, current_y=-0.5)
    
    # Generate Plot: Without Current Disturbance
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), dpi=300, gridspec_kw={'height_ratios': [2.2, 1]})
    ax1.plot(xp1, yp1, 'b--', linewidth=2.5, label='Desired Trajectory / Path (Blue Dotted)')
    ax1.plot(x1, y1, color='#2e7d32', linewidth=2.2, label='Actual Boat Trajectory (Ideal Condition)')
    
    # Draw boat markers along trajectory
    for k in range(0, len(x1), len(x1)//10):
        bx, by, bth = x1[k], y1[k], th1[k]
        boat_poly = np.array([[0.8, 0], [-0.4, 0.4], [-0.4, -0.4]])
        rot = np.array([[np.cos(bth), -np.sin(bth)], [np.sin(bth), np.cos(bth)]])
        transformed = (boat_poly @ rot.T) + np.array([bx, by])
        ax1.add_patch(Polygon(transformed, facecolor='#4caf50', edgecolor='black', zorder=5))
        
    ax1.set_title('Task 2: Autonomous Boat Path Tracking WITHOUT Water Current Disturbance (current_x=0.0, current_y=0.0)', 
                  fontsize=13, fontweight='bold', pad=10)
    ax1.set_xlabel('X Position (m)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Y Position (m)', fontsize=11, fontweight='bold')
    ax1.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9)
    ax1.grid(True, linestyle='--', alpha=0.6)
    ax1.set_aspect('equal')
    
    ax2.plot(t1, ect1, color='#2e7d32', linewidth=2.0, label='Cross-Track Error (m)')
    ax2.set_title('Cross-Track Error e_ct Over Time (Ideal Case)', fontsize=11, fontweight='bold')
    ax2.set_xlabel('Time (seconds)', fontsize=10)
    ax2.set_ylabel('Error (m)', fontsize=10)
    ax2.legend(loc='upper right')
    ax2.grid(True, linestyle='--', alpha=0.6)
    
    plt.tight_layout()
    plot_no_curr = os.path.join(output_dir, "task2_boat_guidance_no_current.png")
    plt.savefig(plot_no_curr, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[SUCCESS] Saved Task 2 (No Current) Plot to {plot_no_curr}")
    
    # Generate Plot: WITH Water Current Disturbance
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), dpi=300, gridspec_kw={'height_ratios': [2.2, 1]})
    ax1.plot(xp2, yp2, 'b--', linewidth=2.5, label='Desired Trajectory / Path (Blue Dotted)')
    ax1.plot(x2, y2, color='#d32f2f', linewidth=2.2, label='Actual Boat Trajectory (With Current Disturbance)')
    
    # Draw boat markers along trajectory
    for k in range(0, len(x2), len(x2)//10):
        bx, by, bth = x2[k], y2[k], th2[k]
        boat_poly = np.array([[0.8, 0], [-0.4, 0.4], [-0.4, -0.4]])
        rot = np.array([[np.cos(bth), -np.sin(bth)], [np.sin(bth), np.cos(bth)]])
        transformed = (boat_poly @ rot.T) + np.array([bx, by])
        ax1.add_patch(Polygon(transformed, facecolor='#f44336', edgecolor='black', zorder=5))
        
    # Draw water current vector arrows
    for cx in np.linspace(5, max(x2)-5, 5):
        for cy in np.linspace(-4, 4, 3):
            ax1.quiver(cx, cy, 0.4, -0.5, color='#0288d1', alpha=0.5, width=0.005, scale=10)
    ax1.text(10, 4, 'Water Current Vector (Vx=0.4 m/s, Vy=-0.5 m/s)', color='#0288d1', fontweight='bold', fontsize=10)
    
    ax1.set_title('Task 2: Autonomous Boat Path Tracking WITH Water Current Disturbance (current_x=0.4, current_y=-0.5)', 
                  fontsize=13, fontweight='bold', pad=10)
    ax1.set_xlabel('X Position (m)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Y Position (m)', fontsize=11, fontweight='bold')
    ax1.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9)
    ax1.grid(True, linestyle='--', alpha=0.6)
    ax1.set_aspect('equal')
    
    ax2.plot(t2, ect2, color='#d32f2f', linewidth=2.0, label='Cross-Track Error with Current (m)')
    ax2.set_title('Cross-Track Error e_ct Over Time (Disturbed Case)', fontsize=11, fontweight='bold')
    ax2.set_xlabel('Time (seconds)', fontsize=10)
    ax2.set_ylabel('Error (m)', fontsize=10)
    ax2.legend(loc='upper right')
    ax2.grid(True, linestyle='--', alpha=0.6)
    
    plt.tight_layout()
    plot_with_curr = os.path.join(output_dir, "task2_boat_guidance_with_current.png")
    plt.savefig(plot_with_curr, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[SUCCESS] Saved Task 2 (With Current) Plot to {plot_with_curr}")

# ==========================================
# CREATIVE BONUS TASK: FIGURE-EIGHT DRONE SIMULATION
# ==========================================
def run_bonus_figure_eight_simulation(t_final=25.0, dt=0.02):
    t = np.arange(0, t_final, dt)
    n = len(t)
    
    # Figure-8 Parametric Trajectory Equation (Lemniscate of Gerono)
    R = 15.0 # Radius scale (m)
    w = 0.25 # Angular frequency (rad/s)
    z_hover = 10.0 # Hover altitude (m)
    
    x_ref = R * np.sin(w * t)
    y_ref = (R / 2.0) * np.sin(2.0 * w * t)
    z_ref = z_hover + 2.0 * np.cos(w * t) # Dynamic 3D figure-8 elevation
    
    # Reference derivatives (velocity)
    dx_ref = R * w * np.cos(w * t)
    dy_ref = R * w * np.cos(2.0 * w * t)
    dz_ref = -2.0 * w * np.sin(w * t)
    
    # Actual drone states
    x = np.zeros(n)
    y = np.zeros(n)
    z = np.zeros(n)
    
    vx = np.zeros(n)
    vy = np.zeros(n)
    vz = np.zeros(n)
    
    # Initial conditions with offset
    x[0], y[0], z[0] = -2.0, 1.0, 8.0
    
    # PID controller gains for 3D trajectory tracking
    kp_xy, kd_xy, ki_xy = 3.5, 2.8, 0.4
    kp_z, kd_z, ki_z = 12.0, 6.0, 2.0
    
    ix, iy, iz = 0.0, 0.0, 0.0
    
    m = 1.2 # kg
    g = 9.81
    
    # Environmental wind disturbance vector
    wind_x = 2.0 * np.sin(0.4 * t) # Dynamic gusting wind
    wind_y = -1.5 * np.cos(0.3 * t)
    wind_z = 0.8 * np.sin(0.2 * t)
    
    for i in range(1, n):
        # Errors
        ex = x_ref[i-1] - x[i-1]
        ey = y_ref[i-1] - y[i-1]
        ez = z_ref[i-1] - z[i-1]
        
        ix += ex * dt
        iy += ey * dt
        iz += ez * dt
        
        dex = dx_ref[i-1] - vx[i-1]
        dey = dy_ref[i-1] - vy[i-1]
        dez = dz_ref[i-1] - vz[i-1]
        
        # Control acceleration commands + Feedforward
        ax_cmd = kp_xy * ex + kd_xy * dex + ki_xy * ix
        ay_cmd = kp_xy * ey + kd_xy * dey + ki_xy * iy
        az_cmd = g + kp_z * ez + kd_z * dez + ki_z * iz
        
        # Physics integration with wind force disturbance
        ax = ax_cmd + wind_x[i-1] / m
        ay = ay_cmd + wind_y[i-1] / m
        az = az_cmd - g + wind_z[i-1] / m
        
        vx[i] = vx[i-1] + ax * dt
        vy[i] = vy[i-1] + ay * dt
        vz[i] = vz[i-1] + az * dt
        
        x[i] = x[i-1] + vx[i] * dt
        y[i] = y[i-1] + vy[i] * dt
        z[i] = z[i-1] + vz[i] * dt
        
    return t, x, y, z, x_ref, y_ref, z_ref, wind_x, wind_y, wind_z

def generate_bonus_plots():
    t, x, y, z, xr, yr, zr, wx, wy, wz = run_bonus_figure_eight_simulation()
    
    fig = plt.figure(figsize=(15, 10), dpi=300)
    
    # 3D Trajectory Plot
    ax3d = fig.add_subplot(2, 2, 1, projection='3d')
    ax3d.plot(xr, yr, zr, 'b--', linewidth=2.0, label='Desired Figure-8 Trajectory')
    ax3d.plot(x, y, z, color='#2e7d32', linewidth=2.2, label='Actual Quadrotor Path (With Wind Disturbance)')
    ax3d.scatter(x[0], y[0], z[0], color='red', s=60, label='Start Point')
    ax3d.scatter(x[-1], y[-1], z[-1], color='green', s=60, label='End Point')
    ax3d.set_title('Creative Bonus: 3D Quadrotor Figure-Eight Trajectory Tracking', fontsize=12, fontweight='bold')
    ax3d.set_xlabel('X (m)', fontsize=9)
    ax3d.set_ylabel('Y (m)', fontsize=9)
    ax3d.set_zlabel('Z Altitude (m)', fontsize=9)
    ax3d.legend(loc='upper right', fontsize=8)
    
    # 2D Plan View (X-Y Figure-8)
    ax2d = fig.add_subplot(2, 2, 2)
    ax2d.plot(xr, yr, 'b--', linewidth=2.2, label='Target Figure-8 Path')
    ax2d.plot(x, y, color='#2e7d32', linewidth=2.0, label='Drone Track')
    ax2d.set_title('2D Projection (X-Y Plane)', fontsize=12, fontweight='bold')
    ax2d.set_xlabel('X Position (m)', fontsize=10)
    ax2d.set_ylabel('Y Position (m)', fontsize=10)
    ax2d.legend(loc='upper right', fontsize=9)
    ax2d.grid(True, linestyle='--', alpha=0.6)
    ax2d.set_aspect('equal')
    
    # Altitude Tracking Z(t)
    ax_z = fig.add_subplot(2, 2, 3)
    ax_z.plot(t, zr, 'b--', linewidth=2.0, label='Desired Altitude Z_ref')
    ax_z.plot(t, z, color='#9c27b0', linewidth=2.0, label='Actual Altitude Z(t)')
    ax_z.set_title('Altitude Tracking Z(t) vs Time', fontsize=12, fontweight='bold')
    ax_z.set_xlabel('Time (s)', fontsize=10)
    ax_z.set_ylabel('Altitude (m)', fontsize=10)
    ax_z.legend(loc='upper right', fontsize=9)
    ax_z.grid(True, linestyle='--', alpha=0.6)
    
    # Tracking Error & Wind Disturbance
    ax_err = fig.add_subplot(2, 2, 4)
    err_3d = np.sqrt((xr - x)**2 + (yr - y)**2 + (zr - z)**2)
    ax_err.plot(t, err_3d, color='#d32f2f', linewidth=2.0, label='3D Euclidean Tracking Error (m)')
    ax_err.plot(t, np.sqrt(wx**2 + wy**2 + wz**2), color='#0288d1', linestyle=':', label='Wind Speed Vector Magnitude (m/s)')
    ax_err.set_title('3D Tracking Error & Dynamic Wind Vector', fontsize=12, fontweight='bold')
    ax_err.set_xlabel('Time (s)', fontsize=10)
    ax_err.set_ylabel('Magnitude', fontsize=10)
    ax_err.legend(loc='upper right', fontsize=9)
    ax_err.grid(True, linestyle='--', alpha=0.6)
    
    plt.tight_layout()
    bonus_path = os.path.join(output_dir, "task3_figure_eight_drone_simulation.png")
    plt.savefig(bonus_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"[SUCCESS] Saved Bonus Figure-Eight Plot to {bonus_path}")

# Run plot generators
if __name__ == "__main__":
    print("Generating simulation plots for assignment deliverables...")
    generate_task1_plots()
    generate_task2_plots()
    generate_bonus_plots()
    print("[ALL DONE] All simulation plots generated successfully!")
