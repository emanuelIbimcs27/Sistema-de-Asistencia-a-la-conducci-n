function [x_est, y_est, theta_est, P_diag, k_gyro, b_gyro, k_avance, n_icp, n_rech] = ekf_fusion( ...
    icp_in, new_scan, seq_scan, x_wheel_in, y_wheel_in, theta_wheel_in, yaw_imu_in, Ts_in)
%#codegen
% Revision diagnostica: escalas fijas, heading encoder+gyro protegido.
% La correccion de posicion usa ganancia restringida y covarianza Joseph.
% MODO=0 verifica prediccion; MODO=1 habilita ICP conservador.
% Requires scan sequence to identify the SAME new scan in Python and Simulink.
% b_gyro output retained for compatibility; bias estimation disabled here.
% =========================================================================
% EKF  ICP (Python) + giroscopio [+ rueda]  -  QCar 1   (v5)
%
% POR QUE CAMBIA RESPECTO A v4
%   v4 metia la pose ACUMULADA del LiDAR como medicion absoluta. La pose
%   del ICP tambien deriva, asi que el filtro terminaba rechazando todo y
%   luego daba saltos. v5 usa el MOVIMIENTO RELATIVO que mide el ICP entre
%   dos escaneos (dx, dy, dtheta) y lo compara con lo que predijeron el
%   giroscopio (+ rueda) entre ESOS MISMOS dos escaneos.
%
% POR QUE CLONES
%   El resultado del ICP llega 0.1-0.3 s tarde (Python). Para comparar el
%   intervalo correcto, en cada escaneo nuevo el EKF guarda (clona) su
%   pose; Python devuelve el numero de secuencia de los dos escaneos que
%   comparo y el EKF usa esos dos clones. Sin esto, cada curva mete error.
%
% QUE CORRIGE A QUE
%   - El giroscopio predice el giro a 30 Hz; el ICP corrige theta, la
%     escala k_gyro y el sesgo b_gyro.
%   - Avance: rueda (USAR_RUEDA = true) o velocidad constante (false);
%     el ICP corrige la escala de la rueda (k_avance) o la velocidad.
%   - Si el ICP no coincide con la prediccion (chi^2) se descarta.
%   - Deja el coche QUIETO 1-2 s al arrancar: ahi aprende el sesgo.
%
% ENTRADAS
%   icp_in  : [contador; seq_ancla; seq_actual; dx; dy; dtheta] desde
%             Python (Stream Client, puerto 18021). (dx,dy,dtheta) es la
%             pose del escaneo actual en el marco del escaneo ancla.
%   new_scan: tag "new" del Ranging Sensor (1 = escaneo nuevo)
%   seq_scan: secuencia del paquete LICP (2a salida de MATLAB Function5)
%   x/y/theta_wheel_in : odometria de rueda (solo si USAR_RUEDA)
%   yaw_imu_in : giro integrado [rad]. CONECTAR theta_wheel (giroscopio
%                integrado con el dt REAL y sesgo corregido en quieto).
%                NO usar yaw_IMU: estimar_yaw integra con Ts fijo y, si el
%                modelo corre mas lento que 30 Hz, gira ~2x menos.
%   Ts_in      : periodo de muestreo [s]
%
% CONVENCION: theta = 0 -> +y, izquierda positiva,
%             avance [dx dy] = ds*[-sin(theta), cos(theta)]
%
% ESTADO: X = [x; y; th; kg; bg; ka; clon_1; ...; clon_NC]  (clon = [x;y;th])
%   kg : escala del giroscopio   bg : sesgo [rad/s]
%   ka : escala de la rueda (con rueda) o velocidad [m/s] (sin rueda)
% VICON NO se usa.
% =========================================================================

% ================= PARAMETROS DE AJUSTE =================
MODO = 1; % 0: solo prediccion; 1: ICP conservador de posicion

USAR_RUEDA = true;     % false: solo IMU + ICP (avance por velocidad cte)
SIGNO_IMU  = 1.0;      % -1 si yaw_IMU gira al reves que el ICP

KG0 = 1.0;   SIG_KG0 = 0.10;   SIG_KG_Q = 0.002;   % escala gyro
BG0 = 0.0;   SIG_BG0 = 0.005;   SIG_BG_Q = 0.0005;  % sesgo gyro [rad/s]
KG_MIN = 0.3; KG_MAX = 3.0;    % amplio por si la entrada de giro no es ~1
KA_MIN = 0.5; KA_MAX = 1.5;

SIG_GYRO   = 0.003;     % [rad/sqrt(s)] ruido angular del gyro
SIG_DS_REL = 0.02;     % [m/m] ruido del avance de rueda
SIG_KA0_R  = 0.15;   SIG_KA_Q_R = 0.0005;          % con rueda: escala ~1
SIG_KA0_V  = 0.30;   SIG_KA_Q_V = 0.50;            % sin rueda: velocidad

SIG_ICP_XY = 0.08;     % [m]   ruido de dx, dy del ICP
SIG_ICP_XR = 0.03;     % [m/m] + proporcional al desplazamiento
SIG_ICP_TH = 0.10;    % [rad] ruido de dtheta del ICP
GATE_ICP   = 16.27;    % chi^2 3 gdl (99.9 %)
TOL_SEQ    = 0;        % pasos de tolerancia al buscar el clon

NC = 40;               % clones guardados (~4 s a 10 Hz)
N0 = 6;  NX = N0 + 3*NC;

% ---------- Forzar a double ----------
icp     = double(icp_in(:));
x_wheel = double(x_wheel_in);
y_wheel = double(y_wheel_in);
theta_wheel = double(theta_wheel_in);
yaw_imu = double(yaw_imu_in);
Ts      = double(Ts_in);

% ================= ESTADO PERSISTENTE =================
persistent X P wprev imuprev init cont_prev slot_seq ptr n_ok n_bad
if isempty(init)
    init = false;
    X = zeros(NX,1);  P = zeros(NX,NX);
    wprev = zeros(3,1);  imuprev = 0;  cont_prev = 0;
    slot_seq = -1e9*ones(NC,1);  ptr = 1;
    n_ok = 0;  n_bad = 0;
end

if ~init
    if USAR_RUEDA
        ka0 = 1.0;  sig_ka0 = SIG_KA0_R;
    else
        ka0 = 0.0;  sig_ka0 = SIG_KA0_V;
    end
    X = zeros(NX,1);
    X(1:6) = [x_wheel; y_wheel; theta_wheel; KG0; BG0; ka0];
    P = zeros(NX,NX);
    P(1:6,1:6) = diag([1e-6, 1e-6, 1e-6, 0, 0, 0]);
    wprev   = [x_wheel; y_wheel; theta_wheel];
    imuprev = yaw_imu;
    cont_prev = icp(1);
    init = true;
end

% ================= PREDICCION (solo los 6 primeros estados) =================
theta_prev = wprev(3);
if USAR_RUEDA
    dxw = x_wheel - wprev(1);
    dyw = y_wheel - wprev(2);
    aw = wprev(3) + wrap(theta_wheel-wprev(3))/2;
    ds_raw = -sin(aw)*dxw + cos(aw)*dyw;   % avance de la rueda
    wprev = [x_wheel; y_wheel; theta_wheel];
    sig_ka_q = SIG_KA_Q_R;
else
    ds_raw = Ts;                                      % ds = velocidad*Ts
    sig_ka_q = SIG_KA_Q_V;
end
g = SIGNO_IMU * wrap(theta_wheel - theta_prev);   % giro crudo del gyro en Ts
imuprev = yaw_imu;

kg = X(4);  bg = X(5);  ka = X(6);
gc = g; % gyro already bias-corrected upstream
dth = kg * gc;
ds  = ka * ds_raw;
a   = X(3) + dth/2;
ca = cos(a);  sa = sin(a);

X(1) = X(1) - ds*sa;
X(2) = X(2) + ds*ca;
X(3) = wrap(X(3) + dth);

F = eye(6);
F(1,3) = -ds*ca;  F(1,4) = -ds*ca*gc/2;  F(1,5) = 0;  F(1,6) = -ds_raw*sa;
F(2,3) = -ds*sa;  F(2,4) = -ds*sa*gc/2;  F(2,5) = 0;  F(2,6) =  ds_raw*ca;
F(3,4) = gc;      F(3,5) = 0;

qds = SIG_DS_REL*abs(ds);
Q = zeros(6,6);
Q(1,1) = (qds*sa)^2 + 1e-8;
Q(2,2) = (qds*ca)^2 + 1e-8;
Q(1,2) = -(qds^2)*sa*ca;   Q(2,1) = Q(1,2);
Q(3,3) = SIG_GYRO^2 * Ts;
Q(4,4) = 0;
Q(5,5) = 0;
Q(6,6) = 0;

P(1:6,1:6)   = F*P(1:6,1:6)*F' + Q;
P(1:6,7:NX)  = F*P(1:6,7:NX);
P(7:NX,1:6)  = P(1:6,7:NX)';

% ================= CLON EN CADA ESCANEO NUEVO =================
if double(new_scan) > 0.5 && ~any(slot_seq == double(seq_scan))
    idx = N0 + 3*(ptr-1) + (1:3);
    X(idx) = X(1:3);
    C = P(1:3,:);
    P(idx,:) = C;
    P(:,idx) = C';
    P(idx,idx) = C(:,1:3);
    slot_seq(ptr) = double(seq_scan);
    ptr = mod(ptr, NC) + 1;
end

% ================= CORRECCION ICP (relativa entre dos clones) =================
if MODO == 1 && isfinite(icp(1)) && icp(1) > 0 && icp(1) ~= cont_prev
    cont_prev = icp(1);
    ia = buscar_clon(slot_seq, icp(2), TOL_SEQ);
    ib = buscar_clon(slot_seq, icp(3), TOL_SEQ);
    zm = icp(4:6);
    if ia > 0 && ib > 0 && ia ~= ib && all(isfinite(zm))
        A = N0 + 3*(ia-1) + (1:3);     % clon del escaneo ancla
        B = N0 + 3*(ib-1) + (1:3);     % clon del escaneo actual
        tha = X(A(3));
        c = cos(tha);  s = sin(tha);
        u = [X(B(1)) - X(A(1)); X(B(2)) - X(A(2))];
        d = [c*u(1) + s*u(2); -s*u(1) + c*u(2)];       % R(-tha)*u
        zp = [d; wrap(X(B(3)) - tha)];

        H = zeros(3,NX);
        H(1:2, B(1:2)) = [c s; -s c];
        H(1:2, A(1:2)) = -[c s; -s c];
        H(1:2, A(3))   = [d(2); -d(1)];
        H(3, B(3)) = 1;   H(3, A(3)) = -1;

        innov = [zm(1:2) - zp(1:2); wrap(zm(3) - zp(3))];
        sxy = SIG_ICP_XY + SIG_ICP_XR*hypot(zm(1), zm(2));
        R = diag([sxy^2, sxy^2, SIG_ICP_TH^2]);
        S = H*P*H' + R;
        d2 = innov' * (S \ innov);

        if d2 < GATE_ICP
            K = (P*H') / S;
            % Conservar orientacion encoder+gyro y escalas.
            K(3:6,:) = 0;
            for jj = 1:NC
                K(N0+3*jj,:) = 0;
            end
            X = X + K*innov;
            X(3) = wrap(X(3));
            for jj = 1:NC
                ii = N0 + 3*jj;
                X(ii) = wrap(X(ii));
            end
            X(4) = min(max(X(4), KG_MIN), KG_MAX);
            if USAR_RUEDA
                X(6) = min(max(X(6), KA_MIN), KA_MAX);
            end
            IKH = eye(NX) - K*H;
            P = IKH*P*IKH' + K*R*K';
            P = (P + P')/2;
            n_ok = n_ok + 1;
        else
            n_bad = n_bad + 1;
        end
    else
        n_bad = n_bad + 1;
    end
end

% ================= SALIDAS =================
x_est     = X(1);
y_est     = X(2);
theta_est = X(3);
P_diag    = [P(1,1); P(2,2); P(3,3)];
k_gyro    = X(4);
b_gyro    = X(5);
k_avance  = X(6);
n_icp     = n_ok;
n_rech    = n_bad;
end

function i = buscar_clon(slot_seq, seq, tol)
    i = 0;
    mejor = tol + 1;
    for j = 1:numel(slot_seq)
        dif = abs(slot_seq(j) - seq);
        if dif < mejor
            mejor = dif;
            i = j;
        end
    end
end

function a = wrap(a)
    a = atan2(sin(a), cos(a));
end