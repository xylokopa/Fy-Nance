# 2dim-DynaSoar_CycleN190.py 108Zeilen06.12.2026
import casadi as ca
import numpy as np
import matplotlib.pyplot as plt
# 1. Symbolic variables & physical constants
x = ca.SX.sym('x', 4)      # [px, pz, vx, vz]               
u = ca.SX.sym('u', 1)      # angle of attack alpha [rad]
h = 0.02                   # step size
# Mass,AspectRatio,AirDensity,GravAcc,AbsoluteWingSurface,PilotControls
m, AR, rho, g, Sref = 1.75, 10.0, 1.2, 9.81, 0.78 # instead m=2.0 A=0.5 0.75
Umin, Umax, Uini, Vini, Hini = -01.0, 4.0, 02.0, 7.5, -15.0 # DYNAMIC SOARING
px, pz, vx, vz = x[0], x[1], x[2], x[3]
# --- 2.5D DynaSoar Wind-Gradient with Alt. h = -pz [m] ---
h_alt = -pz
W_shear = 0.1 * ca.fmax(0.0, h_alt) # standart 2.5 m/s at 10m 
# 180° proxy : +1 climb(vz<0 upwind), -1 dive(vz>0 downwind)
turn_dir = -ca.tanh(vz / 0.5)
# Effective x-airspeed on wing:
vx_air = vx + turn_dir * W_shear   #  <=== replaces vx in Fz !
# 2. Aerodynamics & ODE (evaluated in air mass)
v_norm = ca.sqrt(vx**2 + vz**2)
CL = 2 * ca.pi * u * 10.0 / 12.0  #LiftConstant per rad
CD = 0.01 + CL**2 / (AR * ca.pi)  #ZeroDrag+LiftingDrag   
q = 0.5 * rho * v_norm**2 * Sref  #Bernoulli-PressureFactor
Fx = q * (CL * (vz / v_norm) - CD * (vx_air / v_norm)) ####### x-Comp[N]
Fz = q * (-CL* (vx_air / v_norm) - CD * (vz / v_norm)) + m*g # z-Comp[N]
xh = ca.vertcat(vx, vz, Fx / m, Fz / m)    # StateVector per step-Unit
x_next = x + h * xh                        # State Update per step
# 3. Exact Jacobians via CasADi AD
A = ca.jacobian(x_next, x)
B = ca.jacobian(x_next, u)
my_glider_ode = ca.Function('integrate_airplane_ode',
      [x, u]    , [x_next, A, B],       # input
      ['x', 'u'], ['x_next', 'A', 'B']) # output
N = 125                                 # or 100,190,380,475,570,950
U = ca.SX.sym('U', N)
x_curr = ca.DM([0.0, Hini, Vini, 0.0])  # Init: vx = Vini m/s Alt = Hini
# Forward rollout over N steps (collecting path constraints)
g_list = []                             # IPOPT-collector for pz(t_k)
for k in range(N):
    x_curr, _, _ = my_glider_ode(x_curr, U[k])
    g_list.append(x_curr[1])            # Altitude record pz at EVERY step k
# Define NLP (maximize final horizontal distance px -> minimize -px)
# 2. INSERT 3 term. constr. at t = T (step 570)
g_list.append(x_curr[1] - Hini) # pz(T)-pz(0)== 0
g_list.append(x_curr[2] - Vini) # vx(T)-vx(0)== 0
g_list.append(x_curr[3] - 0.0)  # vz(T)-vz(0)== 0
# 3. Define NLP: maximize horizontal distance px(T)
nlp = {'x': U,
       'f': -x_curr[0],         # Objective: -px(T)
       'g': ca.vertcat(*g_list) # Total 570+3 constraints
}
glide_ipopt = ca.nlpsol('solver', 'ipopt', nlp)
# 4. Contr.+constr. bounds (570 inequ. + 3 equ.)
lbx = np.deg2rad(Umin) * np.ones(N)
ubx = np.deg2rad(Umax) * np.ones(N)
u0  = np.deg2rad(Uini) * np.ones(N)
lbg = np.concatenate([-np.inf*np.ones(N),np.zeros(3)]) 
# last 3entries==0
ubg = np.concatenate([ np.zeros(N),np.zeros(3)])       
# last 3entries==0
solution = glide_ipopt(x0=u0, lbx=lbx, ubx=ubx, lbg=lbg, ubg=ubg)
print(f"Max range px(T): {-float(solution['f']):.2f} m")
# 4. trajectory simulation
u_opt_rad = solution['x'].full().flatten()
u_opt_deg = np.rad2deg(u_opt_rad)
x_sim = ca.DM([0.0, Hini, Vini, 0.0])  # Init : vx = Vini m/s Alt = Hini
t_hist = [0.0]
px_hist = [float(x_sim[0])]
alt_hist = [-float(x_sim[1])]  # Altitude = -pz
v_hist = [np.sqrt(float(x_sim[2])**2 + float(x_sim[3])**2)]
for k in range(N):
    x_sim, _, _ = my_glider_ode(x_sim, u_opt_rad[k])
    t_hist.append((k + 1) * h)
    px_hist.append(float(x_sim[0]))
    alt_hist.append(-float(x_sim[1]))
    v_hist.append(np.sqrt(float(x_sim[2])**2 + float(x_sim[3])**2))
# 5. Grouped Display in 3 stacked windows (subplots)
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 9))
# Graphics 1 : Trajectory (Altitude vs Distance)
ax1.plot(px_hist, alt_hist, color='blue',linewidth=2,label='trajectory')
ax1.axhline(0, color='green',linestyle='--',label='altitude(0 m)')
ax1.set_title("glider flight profile")
ax1.set_xlabel("horizontal distance px [m]")
ax1.set_ylabel("altitude (-pz) [m]")
ax1.grid(True)
ax1.legend()
# Graphics 2 : control-evolution angle of attack u(t)
ax2.step(t_hist, np.append(u_opt_deg, u_opt_deg[-1]), where='post',
                     color='red', linewidth=2,label='angle of attack α')
ax2.axhline(Uini,color='gray',linestyle=':',
                              label=f'ini={Uini}° in [{Umin}°,{Umax}°]')
ax2.set_title(f"N={N} optimal control : flare pull-up")
ax2.set_xlabel("time t [s]")
ax2.set_ylabel("angle α [deg]")
ax2.set_ylim(Umin, Umax)
ax2.grid(True)
ax2.legend() 
# Graphics 3 : evolution of airspeed (kinetic energy)
ax3.plot(t_hist,v_hist, color='purple',linewidth=2,label='airspeed ||v||')
ax3.set_title("evolution of airspeed(energy lost by drag)")
ax3.set_xlabel("time t [s]")
ax3.set_ylabel("airspeed [m/s]")
ax3.grid(True)
ax3.legend()
plt.tight_layout()
fig.canvas.manager.set_window_title("2dim-DynaSoar_CycleN125.py 08.12.2026")
plt.show()
