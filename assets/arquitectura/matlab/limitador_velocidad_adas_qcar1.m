function [throttle_out, limite_kmh, v_lim_mps, estado] = limitador_velocidad_adas_qcar1(throttle_entrada, Vel, det, modo_final, reset)
%#codegen
% QCar1 | Limitador de velocidad en modo ADAS (prototipo a calibrar)  -- v2
% throttle_entrada: salida de la cadena ALTO / rojo / ceda / glorieta
% Vel: velocidad convertida a m/s, etiqueta existente 'Vel'
% det: matriz [7 x 10], fila 1=ID, fila 2=confianza, fila 7=distancia [m]
% modo_final: 0 manual, 1 ADAS
% reset: pulso a 1 al iniciar un nuevo recorrido
% ID20,ID50: ID reales de las clases (no inferidos del modelo)
% Salidas: acelerador limitado, km/h reconocidos, limite efectivo, estado
% estado: 0 sin senal; 1 limite 20; 2 limite 50; 3 manual
%
% Cambio v2: un limite MAS BAJO se aplica en cuanto se confirma la senal
% (asi el coche desacelera antes de la zona). Un limite MAS ALTO queda
% PENDIENTE y solo se aplica cuando el coche recorre la distancia a la
% senal (fila 7 de det); antes se aplicaba en cuanto se veia la senal,
% ~2.6 m antes de llegar a ella.
ID20 = 4; ID50 = 5;
DT = 1/30;
THR_MAX = 0.2;
VEL_MAX = 1.3;
VEL_20 = 20/3.6/10;
VEL_50 = 1.0;
CONF_MIN = 0.80;
CONFIRM_TICKS = 3;  % muestreos de Simulink, NO fotogramas independientes
MARGEN = 0.035;    % m/s: comenzar a limitar antes del maximo
KP = 0.45;         % ajuste preliminar, throttle/(m/s)
KI = 0.12;         % ajuste preliminar, throttle/(m)
I_MAX = 1.0;
D_MIN_OK = 0.15;   % distancias validas de la camara (descarta -1, 0 y 99) [m]
D_MAX_OK = 4.0;
D_SIN_DATO = 2.5;  % distancia supuesta a la senal si la camara no da una valida [m]

persistent limite candidato repeticiones integ pendiente d_pend
if isempty(limite)
    limite = 0;
    candidato = -999;
    repeticiones = 0;
    integ = 0;
    pendiente = 0;     % limite mas alto esperando a que el coche llegue a su senal
    d_pend = 0;        % distancia que falta para esa senal [m]
end
if reset > 0.5
    limite = 0;
    candidato = -999;
    repeticiones = 0;
    integ = 0;
    pendiente = 0;
    d_pend = 0;
end

% Procesar detecciones. Los IDs pueden incluir el valor cero.
encontrado = false;
id_visto = -999;
conf_mejor = -1;
d_visto = -1;
for j = 1:size(det,2)
    id = double(det(1,j));
    conf = double(det(2,j));
    if conf >= CONF_MIN && ((ID20 >= 0 && id == ID20) || (ID50 >= 0 && id == ID50))
        if ~encontrado || conf > conf_mejor
            encontrado = true;
            id_visto = id;
            conf_mejor = conf;
            d_visto = double(det(7,j));
        end
    end
end
if encontrado
    if id_visto == candidato
        repeticiones = min(repeticiones+1,CONFIRM_TICKS);
    else
        candidato = id_visto;
        repeticiones = 1;
    end
    if repeticiones >= CONFIRM_TICKS
        if id_visto == ID20
            nuevo = 20;
        else
            nuevo = 50;
        end
        if limite == 0 || nuevo < limite
            % Mas restrictivo (o primer limite): se aplica de inmediato
            limite = nuevo;
            pendiente = 0;
        elseif nuevo > limite
            % Mas permisivo: se aplica hasta llegar a la senal
            d_ok = d_visto >= D_MIN_OK && d_visto <= D_MAX_OK;
            if pendiente ~= nuevo
                pendiente = nuevo;
                if d_ok
                    d_pend = d_visto;
                else
                    d_pend = D_SIN_DATO;
                end
            elseif d_ok && d_visto < d_pend
                d_pend = d_visto;   % una lectura mas cercana corrige la estimacion
            end
        end
    end
else
    candidato = -999;
    repeticiones = 0;
end

% Avanzar hacia la senal pendiente con la velocidad del coche
if pendiente > 0
    vv = abs(double(Vel));
    if isfinite(vv)
        d_pend = d_pend - vv * DT;
    end
    if d_pend <= 0
        limite = pendiente;
        pendiente = 0;
    end
end

limite_kmh = limite;
if limite == 20
    v_lim_mps = VEL_20;
    estado = 1;
elseif limite == 50
    v_lim_mps = VEL_50;
    estado = 2;
else
    v_lim_mps = VEL_MAX;
    estado = 0;
end
% En modo manual no imponer limitador y evitar acumulacion del integrador.
throttle_out = min(max(double(throttle_entrada),-THR_MAX),THR_MAX);
if modo_final < 0.5
    estado = 3;
    integ = 0;
    return;
end
% Nunca invadir comando de detenerse, marcha atras o freno del conductor.
if throttle_out <= 0
    integ = 0;
    return;
end
v = abs(double(Vel));
if ~isfinite(v)
    % Falla de sensor: no permitir aceleracion adicional en modo ADAS.
    throttle_out = 0;
    integ = 0;
    return;
end
e = (v_lim_mps-MARGEN)-v;
if e <= 0
    throttle_out = 0;  % quita traccion; NO garantiza frenado activo
    integ = 0;
    return;
end
% PI como limite superior del pedal. Nunca acelera por cuenta propia.
integ = min(max(integ+e*DT,0),I_MAX);
u_cap = min(max(KP*e + KI*integ,0),THR_MAX);
throttle_out = min(throttle_out,u_cap);
end