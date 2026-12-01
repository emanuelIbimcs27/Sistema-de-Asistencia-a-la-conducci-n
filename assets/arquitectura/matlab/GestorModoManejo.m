function [modo_final, enlace_ok] = GestorModoManejo(modo_voz, estado_tcp, nuevo, Ts)
%#codegen
% Python decide el modo (voz + boton 4). Aqui solo se valida el enlace.
TIMEOUT = 0.5;            % s sin latido de Python -> modo manual
persistent t_sin_dato
if isempty(t_sin_dato), t_sin_dato = TIMEOUT; end
if nuevo > 0.5
    t_sin_dato = 0;
else
    t_sin_dato = min(t_sin_dato + Ts, TIMEOUT);
end
enlace_ok = double(estado_tcp == 2 && t_sin_dato < TIMEOUT);
if enlace_ok > 0.5 && (modo_voz == 1 || modo_voz == 2)
    modo_final = modo_voz;
else
    modo_final = 0;
end
end