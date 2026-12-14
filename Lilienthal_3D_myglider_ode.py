# Lilienthal_3D_myglider_ode.py 13-12-26
import casadi as ca
import numpy as np
import matplotlib.pyplot as plt

# ==============================================================================
# 1. LILIENTHAL NORMALSEGELAPPARAT & RHINOWER BERGE PARAMETERS
# ==============================================================================
m = 95.0        # Total mass: pilot (~75 kg) + glider (~20 kg) [kg]
S = 14.0        # Wing surface area [m^2]
rho = 1.225     # Air density [kg/m^3]
g = 9.81        # Gravity [m/s^2]
CD0 = 0.08      # Zero-lift drag coefficient
k_ind = 0.075   # Induced drag factor

z_shear = 40.0  # Rhinower Berge ridge crest altitude [m]
delta = 6.0     # Wind-shear transition thickness [m]
kappa = 8.0
# ==============================================================================
# 2. 3D DYNAMIC SOARING ODE: x = [x, y, z, v, gamma, psi], u = [CL, phi]
# ==============================================================================
W_param = ca.MX.sym("W_max")
def my_glider_ode(state, u, W_max, use_2d_switch):
#    One physical engine for all 3 didactic stages:
#      - Stage 1 (Still-Air Albatros): W_max = 0.0, phi = 0.0
#      - Stage 2 (2D Dynamic Soaring): W_max > 0.0, phi = 0.0, use_2d_switch = True
#      - Stage 3 (3D Rhinower Berge) : W_max > 0.0, phi = u[1], use_2d_switch = False
    x, y, z, v, gamma, psi = state[0], state[1], state[2], state[3], state[4], state[5]
    CL, phi = u[0], u[1]
# 1. Wind from +x to -x (headwind psi = 0) Wind & vertical shear (vanishes if W_max == 0)
    arg = (z - z_shear) / delta
    Wx = W_max * 0.5 * (1.0 + ca.tanh(arg))  # 0 m/s in leeward shelter -> W_max above crest
    dWx_dz = (0.5 * W_max / delta) * (1.0 - ca.tanh(arg)**2)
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
# replaces glider_3d_ode(state, u, W_max): # Build RK4 Integrator
x_sym = ca.MX.sym("x", 6)
u_sym = ca.MX.sym("u", 2)
dt_sym = ca.MX.sym("dt")
k1 = my_glider_ode(x_sym, u_sym, W_param, False)
k2 = my_glider_ode(x_sym + 0.5 * dt_sym * k1, u_sym, W_param, False)
k3 = my_glider_ode(x_sym + 0.5 * dt_sym * k2, u_sym, W_param, False)
k4 = my_glider_ode(x_sym + dt_sym * k3, u_sym, W_param, False)
x_next = x_sym + (dt_sym / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
F_rk4 = ca.Function("F_rk4", [x_sym, u_sym, W_param, dt_sym], [x_next])
# ------------------------3. MULTIPLE-SHOOTING 3D PERIODIC NLP------------------
opti = ca.Opti()
N = 120
T = opti.variable()           # Orbit period [s]
X = opti.variable(6, N + 1)   # [x, y, z, v, gamma, psi]
U = opti.variable(2, N)       # [CL, phi]
W_max = opti.variable()       # Minimum required ridge wind [m/s]
dt = T / N
for i in range(N):
    opti.subject_to(X[:, i + 1] == F_rk4(X[:, i], U[:, i], W_max, dt))
# Physical & pilot limits
opti.subject_to(opti.bounded(5.0, X[3, :], 30.0))             # Airspeed v [m/s]
opti.subject_to(opti.bounded(-1.0, X[4, :], 1.0))             # Pitch gamma [rad]
opti.subject_to(opti.bounded(0.15, U[0, :], 1.35))            # Lift coeff CL
opti.subject_to(opti.bounded(-np.deg2rad(65), U[1, :], np.deg2rad(65)))  # Bank phi [rad]
opti.subject_to(X[2, :] >= 5.0)                               # Ground clearance [m]
opti.subject_to(opti.bounded(5.0, W_max, 30.0))               # Wind speed [m/s]
opti.subject_to(opti.bounded(5.0, T, 25.0))                   # Cycle period [s]
# Full 3D Periodic Closure
opti.subject_to(X[1:5, -1] == X[1:5, 0])          # y, z, v, gamma periodic (x drifts freely)
opti.subject_to(X[5, -1] == X[5, 0] + 2 * np.pi)  # Heading completes 1 full 360-deg orbit
# Anchor phase at x=0, y=0, z=z_shear heading into the wind (psi=0)
opti.subject_to(X[0, 0] == 0.0)
opti.subject_to(X[1, 0] == 0.0)
opti.subject_to(X[2, 0] == z_shear)
opti.subject_to(X[5, 0] == 0.0)
opti.minimize(W_max + 0.05 * ca.sumsqr(U[:, 1:] - U[:, :-1]))
# Physically consistent initial guess (drifting downwind at top, upwind at bottom)
theta = np.linspace(0, 2 * np.pi, N + 1)
R_guess = 30.0
opti.set_initial(W_max, 16.0)
opti.set_initial(T, 12.0)
opti.set_initial(X[0, :], -R_guess * (1.0 - np.cos(theta)))
opti.set_initial(X[1, :], R_guess * np.sin(theta))
opti.set_initial(X[2, :], z_shear + 8.0 * np.sin(theta))
opti.set_initial(X[3, :], 13.0)
opti.set_initial(X[4, :], 0.25 * np.cos(theta))
opti.set_initial(X[5, :], theta)
opti.set_initial(U[0, :], 1.0)
opti.set_initial(U[1, :], 0.75)

# ==============================================================================
# 4. SOLVE WITH IPOPT & 3D VISUALIZATION
# ==============================================================================
#opti.solver("ipopt", {"expand": True}, {"max_iter": 4500, "print_level": 5, "tol": 1e-6})
p_opts = {"expand": True}
s_opts = {
    "hessian_approximation": "limited-memory",
    "max_iter": 4500,
    "tol": 1e-6,
    "print_level": 5
}
opti.solver("ipopt", p_opts, s_opts)
sol = opti.solve()

X_opt = sol.value(X)
U_opt = sol.value(U)
T_opt = sol.value(T)
W_opt = sol.value(W_max)
t_grid = np.linspace(0, T_opt, N + 1)

print(f"\n--- 3D Rhinower Berge Dynamic Soaring Solution ---")
print(f"Minimum Ridge Wind W_max : {W_opt:.2f} m/s ({W_opt * 3.6:.1f} km/h)")
print(f"Orbit Period T           : {T_opt:.2f} s")
print(f"Altitude Span z          : {np.min(X_opt[2, :]):.1f} m -> {np.max(X_opt[2, :]):.1f} m")
print(f"Max Bank Angle |phi|     : {np.max(np.abs(np.rad2deg(U_opt[1, :]))):.1f} deg")

fig = plt.figure(figsize=(11, 7))

# 3D Trajectory Plot
ax3d = fig.add_subplot(1, 2, 1, projection="3d")
ax3d.plot(X_opt[0, :], X_opt[1, :], X_opt[2, :], "b-", lw=2.5, label="3D Orbit")
ax3d.scatter([X_opt[0, 0]], [X_opt[1, 0]], [X_opt[2, 0]], color="red", s=50, label="Start/End (psi=0)")
ax3d.set_xlabel("Upwind x [m]")
ax3d.set_ylabel("Crosswind y [m]")
ax3d.set_zlabel("Altitude z [m]")
ax3d.set_title(f"3D Orbit (N={N}, W_max={W_opt:.2f} m/s)")
ax3d.legend()

# Controls & Airspeed Plot
ax1 = fig.add_subplot(2, 2, 2)
ax1.plot(t_grid, X_opt[3, :], "g-", lw=2, label="Airspeed v [m/s]")
ax1.set_ylabel("v [m/s]")
ax1.set_title(f"Period T = {T_opt:.2f} s")
ax1.legend()
ax1.grid(True)

ax2 = fig.add_subplot(2, 2, 4)
ax2.step(t_grid[:-1], U_opt[0, :], where="post", color="purple", lw=2, label="Lift Coeff CL [-]")
ax2.step(t_grid[:-1], np.rad2deg(U_opt[1, :]) / 45.0, where="post", color="orange", lw=1.5, label="Bank phi / 45 deg")
ax2.set_xlabel("Time [s]")
ax2.legend()
ax2.grid(True)

plt.tight_layout()
fig.canvas.manager.set_window_title("Lilienthal_3D_myglider_ode.py 13-12-26")
plt.show()
