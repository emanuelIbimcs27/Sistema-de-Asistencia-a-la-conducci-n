function [throttle_adas, luz_paro, modo, estado] = adas_throttle_rna(flag_stop, flag_yield, flag_round, vel_in, thr_in, flag_sem, color_sem)
%#codegen
% AJUSTE DE THROTTLE A PARTIR DE LAS REDES NEURONALES (STOP, CEDA, GLORIETA, SEMAFORO) - QCar1
%
% Entradas:
%   flag_stop   salida 1 de ADAS_RNA_senalamientos (1 = la red predice infraccion en STOP)
%   flag_yield  salida 2 de ADAS_RNA_senalamientos (1 = infraccion en CEDA EL PASO)
%   flag_round  salida 3 de ADAS_RNA_senalamientos (1 = infraccion en GLORIETA)
%   vel_in      From [Vel]       velocidad en m/s (la MISMA senal que entra a las redes)
%   thr_in      From [throttle]  throttle del conductor (pedal), rango +-0.2
%   flag_sem    salida 'flag'  de ADAS_RNA_semaforos (1 = la red predice que se pasa el semaforo)
%   color_sem   salida 'color' de ADAS_RNA_semaforos (-1 sin semaforo, 0 amarillo, 2 rojo, 7 verde)
%
% Salidas:
%   throttle_adas  throttle que va al QCar (igual al del conductor si no hay intervencion)
%   luz_paro       1 mientras el sistema interviene (unir con un Max a brakeLights)
%   modo           0 = ninguno, 1 = STOP, 2 = CEDA, 3 = GLORIETA, 4 = SEMAFORO
%   estado         0 = LIBRE, 2 = INTERVENCION, 3 = SALIDA (mismos numeros que los bloques ADAS)
%
% Comportamiento:
%   STOP      -> throttle = 0 hasta que el coche se detiene y lo mantiene detenido T_PARO = 2 s
%   SEMAFORO  -> throttle = 0 hasta que el semaforo se pone VERDE (o T_SEM_MAX de seguridad)
%   CEDA      -> recorta el throttle a THR_CEDA durante T_CEDA = 2 s
%   GLORIETA  -> recorta el throttle a THR_GLOR durante T_GLOR = 1.5 s
%   El conductor siempre puede ir mas lento (o frenar), nunca mas rapido.
%
% Prioridad: STOP > SEMAFORO > CEDA > GLORIETA.
%   STOP y SEMAFORO son paros completos: uno nuevo interrumpe un ceda/glorieta en curso.
%
% IMPORTANTE: correr con el mismo periodo que las redes (1/30 s).

% ===================== PARAMETROS (ajustar aqui) =====================
DT        = 1/30;    % paso del modelo [s]

% --- STOP ---
T_PARO     = 2.0;    % tiempo que se mantiene detenido el coche [s]
V_ALTO     = 0.03;   % debajo de esto el coche esta detenido [m/s]
T_PARO_MAX = 8.0;    % seguridad: tiempo maximo total en paro aunque no se detecte "detenido" [s]

% --- SEMAFORO ---
VERDE      = 7;      % id de clase del verde en el detector
T_VERDE    = 0.2;    % el verde debe verse este tiempo seguido para soltar (evita parpadeos del detector) [s]
T_SEM_MAX  = 15.0;   % seguridad: tiempo maximo detenido esperando el verde [s]

% --- CEDA EL PASO ---
THR_CEDA  = 0.07;    % throttle maximo permitido (el maximo actual del QCar es 0.13)
T_CEDA    = 2.0;     % tiempo limitando [s]

% --- GLORIETA ---
THR_GLOR  = 0.07;    % throttle maximo permitido
T_GLOR    = 1.5;     % tiempo limitando [s]

% --- general ---
LUZ_AL_LIMITAR = true;   % encender luz de paro tambien en ceda y glorieta
T_SALIDA_MAX   = 10.0;   % seguridad: si el flag nunca baja, rearmar despues de esto [s]
% =====================================================================

LIBRE = 0; INTERV = 2; SALIDA = 3;
NINGUNO = 0; M_STOP = 1; M_CEDA = 2; M_GLOR = 3; M_SEM = 4;

persistent est md t_int t_quieto t_sal t_verde fs_ant fy_ant fr_ant fm_ant
if isempty(est)
    est = LIBRE; md = NINGUNO; t_int = 0; t_quieto = 0; t_sal = 0; t_verde = 0;
    fs_ant = false; fy_ant = false; fr_ant = false; fm_ant = false;
end

fs  = double(flag_stop(1))  > 0.5;
fy  = double(flag_yield(1)) > 0.5;
fr  = double(flag_round(1)) > 0.5;
fm  = double(flag_sem(1))   > 0.5;
col = double(color_sem(1));
v   = abs(double(vel_in(1)));
thr = double(thr_in(1));

% Flanco de subida: solo se actua cuando el flag PASA de 0 a 1.
% (Las redes sostienen el flag; sin esto se volveria a intervenir al terminar.)
sube_s = fs && ~fs_ant;
sube_y = fy && ~fy_ant;
sube_r = fr && ~fr_ant;
sube_m = fm && ~fm_ant;
fs_ant = fs; fy_ant = fy; fr_ant = fr; fm_ant = fm;

% ---------- Salidas por defecto: el conductor manda ----------
throttle_adas = thr;
luz_paro      = 0;

% ---------- Paros completos: STOP / SEMAFORO interrumpen un ceda o glorieta en curso ----------
paro_en_curso = (est == INTERV) && (md == M_STOP || md == M_SEM);
if sube_s && ~(est == INTERV && md == M_STOP)
    est = INTERV; md = M_STOP; t_int = 0; t_quieto = 0;
elseif sube_m && ~paro_en_curso
    est = INTERV; md = M_SEM; t_int = 0; t_verde = 0;
end

switch est

    case LIBRE
        md = NINGUNO;
        if sube_y
            est = INTERV; md = M_CEDA; t_int = 0;
        elseif sube_r
            est = INTERV; md = M_GLOR; t_int = 0;
        end

    case SALIDA
        % Se regreso el mando; se espera a que la red baje el flag para rearmar
        t_sal = t_sal + DT;
        if md == M_STOP
            activo = fs;
        elseif md == M_CEDA
            activo = fy;
        elseif md == M_GLOR
            activo = fr;
        else
            activo = fm;
        end
        if ~activo || t_sal >= T_SALIDA_MAX
            est = LIBRE; md = NINGUNO;
        end
        % Una senal nueva (flanco de subida) puede entrar mientras tanto
        if sube_y
            est = INTERV; md = M_CEDA; t_int = 0;
        elseif sube_r
            est = INTERV; md = M_GLOR; t_int = 0;
        end

    otherwise
        % INTERV: nada que hacer aqui, se resuelve abajo
end

% ---------- Intervencion ----------
if est == INTERV
    t_int = t_int + DT;

    if md == M_STOP
        throttle_adas = 0;
        luz_paro      = 1;
        if v < V_ALTO
            t_quieto = t_quieto + DT;      % los 2 s cuentan con el coche ya detenido
        end
        if t_quieto >= T_PARO || t_int >= T_PARO_MAX
            est = SALIDA; t_sal = 0;
        end

    elseif md == M_SEM
        throttle_adas = 0;
        luz_paro      = 1;
        if col == VERDE
            t_verde = t_verde + DT;
        else
            t_verde = 0;
        end
        if t_verde >= T_VERDE || t_int >= T_SEM_MAX
            est = SALIDA; t_sal = 0;
        end

    elseif md == M_CEDA
        if thr > THR_CEDA
            throttle_adas = THR_CEDA;      % puede ir mas lento, no mas rapido
        end
        if LUZ_AL_LIMITAR, luz_paro = 1; end
        if t_int >= T_CEDA
            est = SALIDA; t_sal = 0;
        end

    else % M_GLOR
        if thr > THR_GLOR
            throttle_adas = THR_GLOR;
        end
        if LUZ_AL_LIMITAR, luz_paro = 1; end
        if t_int >= T_GLOR
            est = SALIDA; t_sal = 0;
        end
    end
end

modo   = md;
estado = est;
end