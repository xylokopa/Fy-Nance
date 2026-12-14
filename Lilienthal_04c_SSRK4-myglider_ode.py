# Lilienthal_04c_SSRK4-myglider_ode.py 12-12-26
import casadi as ca
import numpy as np
import matplotlib.pyplot as plt
#------------------------- 1. PARAMETERS & INITIAL STATE------------------------
M = 4                   # Desired number of repeated periods
T_single = 5.38         # Single-period duration found at M = 1
N = 30*M                # N~120 with M steps per period min. up to (M=9,N=270)
Hini = 10.0             # Initial altitude & shear layer height [m]
Vini = 10.0             # Initial horizontal airspeed [m/s]
Vz0 = 3.0               # Start at Hini with initial climb Vz0 m/s
m = 95.0                # Mass [kg]
S = 14.0                # Wing area [m^2]
rho = 1.225             # Air density [kg/m^3]
g = 9.81                # Gravity [m/s^2]
CD0 = 0.08              # Zero-lift drag
k_ind = 0.075           # Induced drag factor
W_max = 3.5             # Wind shear amplitude [m/s]
delta = 4.0             # Shear layer thickness [m]
kappa = 8.0             # Smooth climb/dive switch sharpness
 
# -----------2. SINGLE-STEP GLIDER ODE (RK4) IN CARTESIAN [px, pz, vx, vz]------
def my_glider_ode(state, u, W_max, use_2d_switch):
#    One physical engine for all 3 didactic stages:
#      - Stage 1 (Still-Air Albatros): W_max = 0.0, phi = 0.0
#      - Stage 2 (2D Dynamic Soaring): W_max > 0.0, phi = 0.0, use_2d_switch = True
#      - Stage 3 (3D Rhinower Berge) : W_max > 0.0, phi = u[1], use_2d_switch = False
    x, y, z, v, gamma, psi = state[0], state[1], state[2], state[3], state[4], state[5]
    CL, phi = u[0], u[1]
# 1. Wind field & vertical shear (vanishes automatically when W_max == 0)
    arg = (z - z_shear) / delta
    Wx = W_max * ca.tanh(arg)
    dWx_dz = (W_max / delta) * (1.0 - ca.tanh(arg)**2)
# 2. Aerodynamic forces (always computed from true airspeed v)
    q = 0.5 * rho * S * v**2
    L = q * CL
    D = q * (CD0 + k_ind * CL**2)
# 3. Heading projection: synthetic 2D flip OR true 3D cos(psi)
    cos_heading = ca.tanh(kappa * ca.sin(gamma)) if use_2d_switch else ca.cos(psi)
# 4. Equations of motion (+z always UP)
    dx = v * ca.cos(gamma) * cos_heading - Wx
    dy = v * ca.cos(gamma) * ca.sin(psi)
    dz = v * ca.sin(gamma)
    dv = -D / m - g * ca.sin(gamma) + dWx_dz * (v * ca.sin(gamma)) * ca.cos(gamma) * cos_heading
    dgamma = (L*ca.cos(phi))/(m*v) - (g*ca.cos(gamma))/v - dWx_dz*(ca.sin(gamma)**2)*cos_heading
    dpsi = (L * ca.sin(phi)) / (m * v * ca.cos(gamma)) - dWx_dz * ca.tan(gamma) * ca.sin(psi)
    return ca.vertcat(dx, dy, dz, dv, dgamma, dpsi)
# ----3. SINGLE-SHOOTING FORWARD ROLLOUT (MINIMAL TERMINAL CONSTRAINT FRAME)----
z_shear = Hini                          # Align shear center with Hini = 15.0 m
def rk4_runge_kutta(state6, u_cl, dt_step):
    u2 = ca.vertcat(u_cl, 0.0)          # Pin bank angle phi = 0.0 for 2D Stage 2
    f = lambda s: my_glider_ode(s, u2, W_max=W_max, use_2d_switch=True)
    k1 = f(state6)
    k2 = f(state6 + 0.5 * dt_step * k1)
    k3 = f(state6 + 0.5 * dt_step * k2)
    k4 = f(state6 + dt_step * k3)
    return state6 + (dt_step / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
# ---  Define NLP decision variables BEFORE the loop ---------------------------
U = ca.MX.sym("U", N)                   # Control vector [CL_0, ..., CL_{N-1}]
T = ca.MX.sym("T")                      # Free total duration [s]
dt = T / N
# ------------------------------------------------------------------------------
# Convert initial Cartesian (Vini, vz0=1.5) -> Polar (v0, gamma0)
vz_init = 1.5
v0 = np.hypot(Vini, vz_init)
gamma0 = np.arctan2(vz_init, Vini)
# 6-state initial condition: [x, y, z, v, gamma, psi]
x_curr = ca.DM([0.0, 0.0, Hini, v0, gamma0, 0.0])
g_list, lbg, ubg = [], [], []
for k in range(N):
    x_curr = rk4_runge_kutta(x_curr, U[k], dt)
    g_list.append(x_curr[2])            # Index 2 is altitude z (was index 1)
    lbg.append(Hini - 3.5)              # Elastic floor: 11.5 m
    ubg.append(Hini + 3.5)              # Elastic ceiling: 18.5 m
# SECOND TERMINAL CONSTRAINT: match vertical climb rate vz(T) == Vz0
g_list.append(x_curr[3] * ca.sin(x_curr[4]) - Vz0)
lbg.append(0.0)
ubg.append(0.0)
# Objective: maximize total soaring duration T + mild control smoothing
J = -T + 0.05 * ca.sumsqr(U[1:] - U[:-1])
# Pack NLP variables w = [U; T]
w = ca.vertcat(U, T)
lbw = [0.15] * N + [(M - 0.4) * T_single]   # e.g. T >= 19.4 s for M = 4
ubw = [1.35] * N + [(M + 0.4) * T_single]   # e.g. T <= 23.7 s for M = 4
w0  = [0.85] * N + [M * T_single]           # Start right at T = 21.52 s
nlp = {"x": w, "f": J, "g": ca.vertcat(*g_list)}
opts = {"expand": True,"ipopt": {"hessian_approximation": "limited-memory",
                                 "max_iter": 1500,"tol": 1e-6,"print_level": 5}}
solver = ca.nlpsol("solver", "ipopt", nlp, opts)
sol = solver(x0=w0, lbx=lbw, ubx=ubw, lbg=lbg, ubg=ubg)
# --------------4. RE-SIMULATE OPTIMAL ROLLOUT FOR PLOTTING---------------------
# 3. Extract IPOPT solver statistics directly into Python variables
stats = solver.stats()
n_iter = stats["iter_count"]            # e.g., 102
t_ipopt = stats["t_wall_total"]         # e.g., 142.25 s
ret_status = stats["return_status"]     # 'Solve_Succeeded'

w_opt = sol["x"].full().flatten()
U_opt = w_opt[:N]
T_opt = w_opt[N]
dt_opt = T_opt / N

# Simulate optimal trajectory forward
x_sim = ca.DM([0.0, 0.0, Hini, v0, gamma0, 0.0])
traj = [x_sim.full().flatten()]
for k in range(N):
    x_sim = rk4_runge_kutta(x_sim, U_opt[k], dt_opt)
    traj.append(x_sim.full().flatten())
traj = np.array(traj).T

t_grid = np.linspace(0, T_opt, N + 1)
z_traj = traj[2, :]
v_rel = traj[3, :] / Vz0                        # 1) Relative airspeed v / Vz0
vz_rel = (traj[3, :] * np.sin(traj[4, :])) / Vz0  # 1) Relative climb rate vz / Vz0

# 2) Normalized Windshear Switching Function W_eff(z) / Vz0
# Adjust W_max_val and delta_val to match your unified engine parameters
W_max_val = 2.75
delta_val = 0.6
switch_norm = (W_max_val / Vz0) * np.tanh((z_traj - Hini) / delta_val)

# 4) Angle of Attack alpha(t) [deg] derived from Lift Coefficient CL(t)
a0_slope = 4.5       # Finite-wing lift slope [1/rad] for Lilienthal glider
alpha0_deg = -2.0    # Zero-lift angle of attack [deg]
alpha_deg = alpha0_deg + np.rad2deg(U_opt / a0_slope)

print(f"\n--- Stage 2 Unified-Engine Implant Solved ({ret_status}) ---")
print(f"IPOPT Iterations : {n_iter} (Wall time: {t_ipopt:.2f} s)")
print(f"Duration T       : {T_opt:.2f} s (M = {M}, N = {N})")
print(f"Altitude Span z  : {np.min(z_traj):.2f} m -> {np.max(z_traj):.2f} m")
print(f"Alpha Span       : {np.min(alpha_deg):.1f} deg -> {np.max(alpha_deg):.1f} deg")

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True)

# --- UPPER SUBPLOT: Altitude z(t) + Normalized Windshear Switching Overlay ---
l1 = ax1.plot(t_grid, z_traj, "b-", lw=2, label="Altitude z(t) [m]")
l2 = ax1.axhline(Hini + 3.5, color="red", ls="--", lw=1.1, label="Elastic Fence [11.5 m, 18.5 m]")
ax1.axhline(Hini - 3.5, color="red", ls="--", lw=1.1)
l3 = ax1.axhline(Hini, color="gray", ls=":", lw=1.0, label=f"Shear Center z_shear = {Hini} m")
ax1.set_ylabel("Altitude z [m]", color="blue")

# Right y-axis for the green square-like switching function W_eff / Vz0
ax1_r = ax1.twinx()
l4 = ax1_r.plot(t_grid, switch_norm, color="limegreen", lw=2.2, alpha=0.85,
                label="Norm. Shear Switch W_eff / Vz0 [-]")
ax1_r.set_ylabel("Normalized Wind Switch [-]", color="green")
ax1_r.set_ylim(-1.6, 1.6)

# Combine legends from both axes cleanly
lines_top = l1 + [l2, l3] + l4
labels_top = [ln.get_label() for ln in lines_top]
ax1.legend(lines_top, labels_top, loc="upper right", fontsize=8.5)
ax1.set_title(f"RK4_1Shot(M={M}, N={N}, Vz0={Vz0}, T={T_opt:.2f} s) | IPOPT Iter={n_iter} ({t_ipopt:.1f} s)")
ax1.grid(True)

# --- LOWER SUBPLOT: Controls (CL, alpha) & Vz0-Normalized Speeds ---
ax2.step(t_grid[:-1], U_opt, where="post", color="purple", lw=2, label="Lift Coeff CL [-]")
ax2.step(t_grid[:-1], alpha_deg / 5.0, where="post", color="darkorange", lw=1.8,
         label="Angle of Attack alpha / 5 [deg]")
ax2.plot(t_grid, v_rel, "g-", lw=1.6, label="Rel. Airspeed v / Vz0 [-]")
ax2.plot(t_grid, vz_rel, "c--", lw=1.4, label="Rel. Climb Rate vz / Vz0 [-]")
ax2.set_xlabel("Time [s]")
ax2.set_ylabel("Controls & Vz0-Norm. Speeds")
ax2.legend(loc="upper right", fontsize=8.5)
ax2.grid(True)

plt.tight_layout()
fig.canvas.manager.set_window_title("Lilienthal_04c_SSRK4-myglider_ode.py")
plt.show()


