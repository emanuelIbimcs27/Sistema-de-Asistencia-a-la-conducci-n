function [x, y, theta, ds, dth, v, wz_c, dt, quieto] = odometria_encoder_gyro(enc_counts, wz, t_wall, reset)
%#codegen
% =========================================================================
% ODOMETRIA ENCODER + GIROSCOPIO  -  QCar 1   (v1)
%
% Reemplaza al bloque Bicycle Kinematic Model dentro de "WHEEL Odometry".
%   - Distancia (ds): DIFERENCIA de cuentas del encoder del motor
%     (no depende del tiempo de muestreo, no se pierde si hay overruns).
%   - Giro (dth): giroscopio z integrado con el dt REAL (reloj de pared).
%   - Si el encoder no se mueve -> coche quieto: no integra giro y
%     re-estima el sesgo del giroscopio (zero-velocity update).
%
% ENTRADAS
%   enc_counts : cuentas del encoder YA desenvueltas (salida "Unwrap 2^24"
%                de basicQCarIO1)                                [cuentas]
%   wz         : velocidad angular z del IMU (tag wz_IMU)        [rad/s]
%   t_wall     : tiempo de reloj de pared (tag time_simulation)  [s]
%   reset      : 1 -> reinicia la pose a (0,0,0)
%
% CONVENCION (la misma del EKF):
%   theta = 0 -> el coche apunta a +y ; giro a la izquierda = positivo
%   avance:  [dx dy] = ds * [-sin(theta), cos(theta)]
%   Inicio:  (0 m, 0 m, 0 rad)
% =========================================================================

% ------------------------- PARAMETROS ------------------------------------
CUENTAS_REV  = 720*4;                 % E8T-720 en cuadratura
REL_ENGRANE  = (13*19)/(70*37);       % motor -> rueda (Quanser, QCar1)
R_RUEDA      = 0.066/2;               % [m]
K_DIST       = 1.0;    % CALIBRAR: distancia_VICON / distancia_odometria
SIGNO_ENC    = 1.0;    % -1 si al avanzar hacia adelante ds sale negativo
SIGNO_GYRO   = 1.0;    % -1 si al girar a la IZQUIERDA wz sale negativo
K_GYRO       = 1.0;    % CALIBRAR: giro_VICON / giro_odometria (deberia ~1)

DT_NOM        = 1/30;  % [s] respaldo si el dt medido es invalido
DT_MAX        = 0.5;   % [s] dt mayor a esto se considera invalido
N_QUIETO      = 15;    % muestras seguidas sin moverse (=0.5 s a 30 Hz)
CUENTAS_RUIDO = 1;     % |dcuentas| <= esto se considera "sin movimiento"
ALFA_BIAS     = 0.02;  % filtro del sesgo (~1.7 s de constante a 30 Hz)
WZ_MAX_QUIETO = 0.05;  % [rad/s] si estando quieto gira mas que esto, no aprende sesgo

M_POR_CUENTA = K_DIST * 2*pi*R_RUEDA*REL_ENGRANE / CUENTAS_REV;   % [m/cuenta]

% ------------------------- ESTADO ----------------------------------------
persistent X cnt_prev t_prev bias n_quieto init
if isempty(init)
    X        = zeros(3,1);
    cnt_prev = 0;
    t_prev   = 0;
    bias     = 0;
    n_quieto = 0;
    init     = false;
end

c  = double(enc_counts);
w  = SIGNO_GYRO * double(wz);
tw = double(t_wall);

% Valores por defecto de las salidas
ds = 0;  dth = 0;  v = 0;  dt = DT_NOM;  quieto = false;

if ~init || reset > 0.5
    % Primera muestra o reinicio: toma referencia, no integra
    X        = zeros(3,1);
    cnt_prev = c;
    t_prev   = tw;
    n_quieto = 0;
    init     = true;
else
    % ---- dt real ----
    dt = tw - t_prev;
    if ~(dt > 0) || dt > DT_MAX
        dt = DT_NOM;
    end
    t_prev = tw;

    % ---- distancia por encoder ----
    dcnt     = c - cnt_prev;
    cnt_prev = c;
    ds       = SIGNO_ENC * dcnt * M_POR_CUENTA;

    % ---- deteccion de coche quieto ----
    if abs(dcnt) <= CUENTAS_RUIDO
        n_quieto = min(n_quieto + 1, 10000);
    else
        n_quieto = 0;
    end
    quieto = n_quieto >= N_QUIETO;

    % ---- giro por giroscopio ----
    if quieto
        ds = 0;                               % ignora jitter del encoder
        if abs(w - bias) < WZ_MAX_QUIETO
            bias = bias + ALFA_BIAS*(w - bias);   % aprende el sesgo
        end
        dth = 0;                              % quieto -> no gira
    else
        dth = K_GYRO * (w - bias) * dt;
    end

    % ---- integracion (punto medio) ----
    a    = X(3) + dth/2;
    X(1) = X(1) - ds*sin(a);
    X(2) = X(2) + ds*cos(a);
    X(3) = wrap_ang(X(3) + dth);

    v = ds / dt;
end

wz_c  = w - bias;
x     = X(1);
y     = X(2);
theta = X(3);
end

function a = wrap_ang(a)
a = atan2(sin(a), cos(a));
end