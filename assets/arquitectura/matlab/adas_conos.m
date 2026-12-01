function [steering_final, throttle_final, dir_izq, dir_der, luz_paro, estado, d_cono, y_cono] = ...
    adas_conos(steer_in, throttle_in, det, K, pose, nuevo, vel, marcha, mapa)
%#codegen
% EVASION DE CONOS - QCar1   (version 1)
% Va AL FINAL de la cadena: lo que sale de aqui es lo que llega al QCar,
% por eso la evasion siempre le gana al mantenimiento de carril.
%
% Entradas:
%   steer_in     From [steering_adas]     steering que SALE de adas_carril [rad] (+ = izquierda)
%   throttle_in  From [throttle_adas]     throttle que SALE de adas_glorieta
%   det          From [matrix_detection]  [7 x 10]: id, conf, x1, y1, x2, y2, distancia[m]
%   K            From [intrin_rgb]        intrinsecos de la camara RGB (3x3)
%   pose         [x; y; theta]            la misma pose de VICON que usa adas_carril
%   nuevo        From [new_POSE]          1 cuando llego una pose nueva
%   vel          From [Vel]               velocidad del motor en cuentas/s
%   marcha       From [marcha]            1 = drive, -1 = reversa, 0 = neutral
%   mapa         Constant MAPA_QCAR       [N x 5]: x, y, theta, kappa, d_cruce
%
% Salidas:
%   steering_final  steering que va al QCar
%   throttle_final  throttle que va al QCar
%   dir_izq         direccional izquierda, ya parpadeando (0/1)
%   dir_der         direccional derecha, ya parpadeando (0/1)
%   luz_paro        1 mientras el sistema tiene frenado el coche
%   estado          0 = LIBRE     (sin cono en la trayectoria, manda el conductor)
%                   1 = SOSPECHA  (cono en la trayectoria entre 1 m y 0.4 m; se vigila
%                                  si el conductor lo evade solo)
%                   2 = SALE_IZQ  (direccional izquierda, cambio al carril izquierdo)
%                   3 = REBASE    (en el carril izquierdo hasta dejar atras el cono)
%                   4 = REGRESO   (direccional derecha, vuelve a su carril)
%                   5 = FRENADO   (no hay por donde evadir: se detiene antes del cono)
%   d_cono          distancia al cono que se esta vigilando [m] (-1 si no hay)
%   y_cono          posicion lateral de ese cono respecto a la trayectoria del coche [m]
%                   (+ = cono a la izquierda; 0 = justo enfrente). Para depurar
%
% Idea:
%   1) Con la distancia y el centro de la caja se calcula donde esta el cono
%      en METROS respecto al coche (por eso no importa si la caja sale en el
%      pixel 150 o en el 590: en curva el cono se ve de lado pero sigue
%      estando en el camino).
%   2) Con el steering actual se predice por donde va a pasar el coche. Si el
%      conductor ya esta girando para evadir, la trayectoria deja de pasar
%      por el cono y el sistema NO interviene.
%   3) Si llega a la distancia minima y sigue en ruta de choque, el sistema
%      toma el steering y sigue el mapa de carriles con un corrimiento a la
%      izquierda de un carril (rebase). Al dejar atras el cono, regresa.
%   4) Si en el carril izquierdo aparece otro cono, regresa a su carril (lo
%      evade por la derecha). Si no hay por donde, frena.

% ===================== PARAMETROS (ajustar aqui) =====================
DT        = 1/30;    % paso del modelo [s]
K_VEL     = (1/(720*4)) * ((13*19)/(70*37)) * 2*pi * 0.033;  % cuentas/s -> m/s

% --- como reconocer el cono en la matriz ---
ID_CONO   = 1;       % id de la clase cono
CONF_MIN  = 0.85;    % confianza minima
N_CONF    = 3;       % detecciones acumuladas para confirmar el cono
N_FUERA   = 6;       % frames seguidos sin cono en la trayectoria para soltar la sospecha
N_SUELTA  = 15;      % frames seguidos con paso libre para soltar el freno

% --- medicion de distancia ---
D_SENS_LO = 0.15;    % distancias validas del sensor (descarta -1, 0 y 99)
D_SENS_HI = 4.0;
ANCHO_CONO = 0.07;   % [m] (con fx da la distancia geometrica = fx * 0.07 / ancho de caja)
W_MIN     = 8;       % ancho minimo de caja para usar la geometrica [px]
BORDE     = 3;       % si la caja toca el borde del frame, su ancho no sirve [px]
ANCHO_IMG = 640;
TOL_GEOM  = 0.30;    % la profundidad se acepta si difiere < 30 % de la geometrica

% --- geometria ---
ANCHO_COCHE  = 0.21; % [m]
ANCHO_CARRIL = 0.36; % [m]
L_EJES    = 0.256;   % distancia entre ejes [m]
STEER_MAX = 0.5;     % [rad]
SIGNO_STEER = 1;     % igual que en adas_carril
L_CAM     = 0.20;    % de la camara hacia atras hasta el eje trasero [m] (para predecir la trayectoria)
L_CAM_POSE = 0.10;   % de la camara hacia atras hasta el punto de la pose de VICON [m]
L_FRENTE  = 0.15;    % igual que en adas_carril
MARGEN    = 0.04;    % holgura lateral extra entre coche y cono [m]

% --- zona de sospecha y disparo ---
D_SOSP    = 1.0;     % el cono se empieza a vigilar a esta distancia [m]
D_MIN     = 0.40;    % distancia minima para lanzar la maniobra [m] (cono centrado, en recta)
                     % En curva a la izquierda o con el cono cargado a la izquierda
                     % hace falta mas espacio: la funcion alarga sola esta distancia
T_REACC   = 0.15;    % retraso del sistema: se suma v*T_REACC a la distancia de disparo [s]
D_TARDE   = 0.25;    % mas cerca que esto ya no alcanza a evadir: frena [m]
F_TARDE   = 0.80;    % si el cono aparece a menos de este % de la distancia de disparo, tambien frena
D_VIS     = 0.35;    % mas cerca que esto el cono puede salirse del frame por abajo [m]

% --- maniobra ---
OFFSET    = 0.36;    % corrimiento lateral del rebase [m] (un carril completo)
L_COLA    = 0.50;    % de la camara a la defensa trasera + holgura [m]:
                     % el regreso empieza cuando avanzo  d_cono + L_COLA
D_REGRESO = 0.50;    % metros en los que el corrimiento baja de OFFSET a 0 [m]
E_FIN     = 0.05;    % error lateral para dar por terminado el cambio de carril [m]
THR_MAN   = 0.09;    % throttle maximo durante la maniobra
T_MAX     = 15;      % tiempo maximo de maniobra; despues se regresa el mando [s]
D_IZQ     = 0.80;    % se revisa que el carril izquierdo este libre hasta esta distancia [m]
EVADIR_EN_CRUCE = false;  % false: cerca de una interseccion no rebasa, frena
D_CRUCE   = 0.45;    % que tan cerca de la interseccion cuenta como "en el cruce" [m]

% --- seguidor del mapa (mismas ganancias que adas_carril, mas firme) ---
K_LAT     = 2.5;
V0        = 0.30;
K_PSI     = 1.0;
W_BAJA    = 2.0;     % rapidez con que se regresa el steering al conductor [1/s]
D_BUSCA   = 0.30;    % radio de busqueda de nodos [m]
RUMBO_MAX = 1.2;     % [rad]
T_POSE    = 0.30;    % sin pose nueva por mas de esto no hay referencia [s]

% --- direccionales ---
PERIODO   = 0.7;     % periodo del parpadeo [s]
% =====================================================================

LIBRE = 0; SOSPECHA = 1; SALE_IZQ = 2; REBASE = 3; REGRESO = 4; FRENADO = 5;
MEDIO = ANCHO_COCHE / 2 + ANCHO_CONO / 2 + MARGEN;   % 0.18 m: mas cerca que esto, choca

persistent est n_conf n_fuera d_est y_est yc_est zf ycf bloq s d0 s_reg off w e_prev t_sin t_man t_blink
if isempty(est)
    est = LIBRE; n_conf = 0; n_fuera = 0; d_est = 0; y_est = 0; yc_est = 0; zf = 0; ycf = 0; bloq = false;
    s = 0; d0 = 0; s_reg = 0; off = 0; w = 0; e_prev = 0;
    t_sin = 1000; t_man = 0; t_blink = 0;
end

sd  = min(max(double(steer_in(1)), -STEER_MAX), STEER_MAX);
thr = double(throttle_in(1));
v   = abs(K_VEL * double(vel(1)));
x   = double(pose(1));
y   = double(pose(2));
th  = double(pose(3));

% ---------- 1. Intrinsecos (acepta K o K transpuesta) ----------
Kd = double(K);
fx = Kd(1, 1);
if abs(Kd(1, 3)) > 1
    cx = Kd(1, 3);
else
    cx = Kd(3, 1);
end
if fx < 1
    fx = 610; cx = 320;        % por si la camara aun no entrega intrinsecos
end

% ---------- 2. Referencia de carril (igual que adas_carril) ----------
t_sin = min(t_sin + DT, 1000);
if double(nuevo(1)) ~= 0
    t_sin = 0;
end
pose_ok = isfinite(x) && isfinite(y) && isfinite(th) && t_sin <= T_POSE;

xf = x - L_FRENTE * sin(th);
yf = y + L_FRENTE * cos(th);
% el carril propio se busca donde deberia estar: el frente del coche
% recorrido de regreso el error lateral del paso anterior
xb = xf + e_prev * cos(th);
yb = yf + e_prev * sin(th);

ref_ok  = false;
e_lat   = 0;      % error lateral del frente respecto a SU carril [m] (+ = izquierda)
e_cen   = 0;      % lo mismo, del centro del coche
e_psi   = 0;
dth_c   = 0;      % rumbo del coche respecto al carril [rad]
kappa   = 0;
d_cruce = 99;
if pose_ok
    mejor = 1e9;
    N = size(mapa, 1);
    for i = 1:N
        dxb = xb - double(mapa(i, 1));
        dyb = yb - double(mapa(i, 2));
        d   = sqrt(dxb * dxb + dyb * dyb);
        if d > D_BUSCA
            continue;
        end
        thn = double(mapa(i, 3));
        dth = atan2(sin(th - thn), cos(th - thn));
        if abs(dth) > RUMBO_MAX
            continue;
        end
        if d < mejor
            mejor  = d;
            ref_ok = true;
            kn     = double(mapa(i, 4));
            dx     = xf - double(mapa(i, 1));
            dy     = yf - double(mapa(i, 2));
            e_lat  = -dx * cos(thn) - dy * sin(thn) + 0.5 * kn * L_FRENTE^2;
            e_cen  = -(x - double(mapa(i, 1))) * cos(thn) - (y - double(mapa(i, 2))) * sin(thn);
            e_psi  = dth + kn * L_FRENTE;
            dth_c  = dth;
            kappa  = kn;
            d_cruce = double(mapa(i, 5));
        end
    end
end
if ref_ok
    e_prev = e_lat;
elseif est == LIBRE || est == SOSPECHA
    e_prev = 0;
end

% ---------- 3. Conos de la matriz ----------
% a) el mas cercano en la trayectoria que predice el steering actual
% b) si hay alguno en el carril propio / en el carril izquierdo (con el mapa)
kap_c = tan(SIGNO_STEER * sd) / L_EJES;    % curvatura que lleva el coche ahora

hay_ruta = false;  d_ruta = 99;  y_ruta = 0;  yc_ruta = 0;
hay_prop = false;  d_prop = 99;  yc_prop = 0;   % cono en su carril
hay_izq  = false;  d_izq  = 99;  yc_izq  = 0;   % cono en el carril izquierdo
for i = 1:size(det, 2)
    if double(det(1, i)) ~= ID_CONO || double(det(2, i)) <= CONF_MIN
        continue;
    end
    x1 = double(det(3, i));
    x2 = double(det(5, i));
    wc = x2 - x1;
    u  = 0.5 * (x1 + x2);

    % distancia: profundidad validada con el tamano de la caja
    zp = double(det(7, i));
    prof_ok = zp >= D_SENS_LO && zp <= D_SENS_HI;
    geom_ok = wc >= W_MIN && x1 > BORDE && x2 < ANCHO_IMG - BORDE;
    z = -1;
    if geom_ok
        zg = fx * ANCHO_CONO / wc;
        if prof_ok && abs(zp - zg) <= TOL_GEOM * zg
            z = zp;
        else
            z = zg;
        end
    elseif prof_ok
        z = zp;
    end
    if z < 0
        continue;
    end

    yc = -z * (u - cx) / fx;               % lateral en el marco del coche (+ = izquierda)

    % a) respecto a la trayectoria predicha
    y_r = lateral_arco(z + L_CAM, yc, kap_c);   % 0 = el coche le pasa por encima
    if abs(y_r) < MEDIO && z <= D_SOSP && z < d_ruta
        hay_ruta = true; d_ruta = z; y_ruta = y_r; yc_ruta = yc;
    end

    % b) respecto al carril (solo con referencia de mapa)
    if ref_ok
        xp  = z + L_CAM_POSE;
        y_l = lateral_arco(xp * cos(dth_c) - yc * sin(dth_c), ...
                           e_cen + xp * sin(dth_c) + yc * cos(dth_c), kappa);
        if abs(y_l) < MEDIO && z < d_prop
            hay_prop = true; d_prop = z; yc_prop = yc;
        end
        if abs(y_l - OFFSET) < MEDIO && z < d_izq
            hay_izq = true; d_izq = z; yc_izq = yc;
        end
    end
end

% ---------- 4. Salidas por defecto: manda lo que viene de la cadena ----------
steering_final = sd;
throttle_final = thr;
luz_paro       = 0;
izq = false;
der = false;
frena = false;
manda = false;      % true = el sistema lleva el steering

% Reversa o neutral: no se interviene
if double(marcha(1)) ~= 1
    est = LIBRE; n_conf = 0; w = 0; off = 0;
end

% ---------- 5. Maquina de estados ----------
switch est

    case LIBRE
        if hay_ruta
            n_conf = n_conf + 1;
        elseif n_conf > 0
            n_conf = n_conf - 1;
        end
        if n_conf >= N_CONF && hay_ruta && double(marcha(1)) == 1
            est = SOSPECHA; d_est = d_ruta; y_est = y_ruta; yc_est = yc_ruta;
            n_conf = 0; n_fuera = 0; bloq = false;
        end

    case SOSPECHA
        % distancia al cono: lo que se ve; si parpadea, se avanza con la velocidad
        if hay_ruta
            d_est = d_ruta; y_est = y_ruta; yc_est = yc_ruta; n_fuera = 0;
        else
            d_est = d_est - v * DT;
            n_fuera = n_fuera + 1;
        end

        % de cerca el carril izquierdo ya no cabe en la imagen: se revisa
        % desde lejos y se recuerda si hay un cono ahi
        if hay_izq && d_izq <= d_est + D_IZQ
            bloq = true;
        end

        % distancia de disparo: D_MIN vale para un cono centrado en recta.
        % Se alarga si hay que moverse mas (cono cargado a la izquierda) o si
        % queda menos volante disponible (ya va girando a la izquierda)
        k_max  = tan(STEER_MAX) / L_EJES;
        k_disp = max(k_max - kap_c, 0.3 * k_max);
        mover  = max(MEDIO + y_est, 0.5 * MEDIO);
        factor = max(1, sqrt((mover / MEDIO) * (k_max / k_disp)));
        d_accion = min(D_MIN * factor, 0.9 * D_SOSP) + v * T_REACC;

        if n_fuera >= N_FUERA
            est = LIBRE;                   % el conductor lo evadio solo (o ya no esta)
        elseif d_est <= d_accion && thr > 0
            % sigue en ruta de choque: hay por donde rebasar?
            en_cruce = (d_cruce < D_CRUCE) && ~EVADIR_EN_CRUCE;
            libre_iz = ~bloq;
            a_tiempo = d_est > max(D_TARDE, F_TARDE * d_accion);
            if ref_ok && ~en_cruce && libre_iz && a_tiempo
                est = SALE_IZQ;
                s = 0; d0 = d_est; off = OFFSET; t_man = 0; w = 1;
            else
                est = FRENADO; frena = true;
                zf = d_est; ycf = yc_est; n_fuera = 0;
            end
        end

    case {SALE_IZQ, REBASE}
        manda = true;
        izq   = (est == SALE_IZQ);
        s     = s + v * DT;
        t_man = t_man + DT;
        off   = OFFSET;
        paso_cono = (s >= d0 + L_COLA);    % la defensa trasera ya dejo atras el cono

        if est == SALE_IZQ && ref_ok && e_lat >= OFFSET - E_FIN
            est = REBASE;
        end

        if hay_izq && d_izq <= D_MIN + v * T_REACC + 0.15
            % cono en el carril izquierdo
            if paso_cono
                est = REGRESO; s_reg = s;  % lo evade regresando a su carril (por la derecha)
            else
                est = FRENADO; frena = true;   % cono a los dos lados: no hay paso
                zf = d_izq; ycf = yc_izq; n_fuera = 0;
            end
        elseif paso_cono
            est = REGRESO; s_reg = s;
        elseif t_man >= T_MAX
            est = LIBRE;
        end

    case REGRESO
        manda = true;
        der   = true;
        s     = s + v * DT;
        t_man = t_man + DT;
        off   = OFFSET * max(0, 1 - (s - s_reg) / D_REGRESO);

        if hay_prop && d_prop <= D_MIN + v * T_REACC && off > 0.5 * OFFSET
            est = FRENADO; frena = true;   % hay otro cono justo donde iba a regresar
            zf = d_prop; ycf = yc_prop; n_fuera = 0;
        elseif (off <= 0 && ref_ok && abs(e_lat) <= E_FIN) || ...
               (s - s_reg >= 2.5 * D_REGRESO) || t_man >= T_MAX
            est = LIBRE; off = 0;          % w baja con rampa: el mando regresa suave
        end

    otherwise   % FRENADO
        frena = true;
        % El coche esta detenido, asi que el cono sigue donde se vio por
        % ultima vez (zf, ycf) aunque de tan cerca ya no salga en la imagen.
        % Se suelta cuando el conductor gira el volante hacia donde si hay
        % paso, o cuando quitan el cono (solo si estaba a una distancia visible).
        % Tambien se suelta al meter reversa (ver arriba).
        con_paso = abs(lateral_arco(zf + L_CAM, ycf, kap_c)) >= MEDIO;
        if ~hay_ruta && (con_paso || zf >= D_VIS)
            n_fuera = n_fuera + 1;
        else
            n_fuera = 0;
        end
        if n_fuera >= N_SUELTA
            est = LIBRE; n_conf = 0;
        end
end

% ---------- 6. Steering ----------
if manda
    w = 1;
else
    w = max(0, w - W_BAJA * DT);           % al terminar, se regresa el mando poco a poco
end

if w > 0
    if ref_ok
        den = 1 - kappa * off;             % curvatura del camino recorrido 'off' a la izquierda
        if den < 0.3, den = 0.3; end
        s_sis = atan(L_EJES * kappa / den) - K_PSI * e_psi ...
                - atan(K_LAT * (e_lat - off) / (V0 + v));
        s_sis = SIGNO_STEER * min(max(s_sis, -STEER_MAX), STEER_MAX);
        steering_final = (1 - w) * sd + w * s_sis;
    elseif manda
        frena = true;                      % a media maniobra y sin pose: se detiene y espera
    end
end

% ---------- 7. Throttle y luces ----------
if frena
    throttle_final = 0;
    luz_paro       = 1;
elseif manda
    throttle_final = min(thr, THR_MAN);
end

t_blink = t_blink + DT;
if ~(izq || der || est == FRENADO)
    t_blink = 0;                           % cada maniobra empieza con la luz encendida
end
parpadeo = mod(t_blink, PERIODO) < PERIODO / 2;
dir_izq = double((izq || est == FRENADO) && parpadeo);   % FRENADO = intermitentes
dir_der = double((der || est == FRENADO) && parpadeo);

estado = est;
if est == SOSPECHA
    d_cono = d_est;  y_cono = y_est;
elseif hay_ruta
    d_cono = d_ruta; y_cono = y_ruta;
else
    d_cono = -1;     y_cono = 0;
end
end


function d = lateral_arco(xa, ya, kap)
% Posicion lateral de un punto (xa adelante, ya a la izquierda) respecto a un
% arco que sale del origen hacia adelante con curvatura kap (+ = izquierda).
% Resultado: + = el punto queda a la izquierda del arco, 0 = sobre el arco.
if abs(kap) < 1e-3
    d = ya;
else
    R = 1 / kap;
    d = sign(R) * (abs(R) - sqrt(xa * xa + (ya - R) * (ya - R)));
end
end