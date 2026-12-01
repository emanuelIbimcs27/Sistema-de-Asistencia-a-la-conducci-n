
function alerta = alerta_semaforo_voz(color_sem, modo, estado)
%#codegen
% ALERTAS DE SEMAFORO QCAR1
%
% color_sem:
%  -1 = sin semaforo
%   0 = amarillo
%   2 = rojo
%   7 = verde
%
% modo:
%   4 = intervencion por semaforo
%
% estado:
%   2 = ADAS interviniendo
%
% Salida:
% 0 = silencio
% 1 = alerta preventiva de rojo
% 2 = maniobra realizada

persistent fase sin_rojo

if isempty(fase)
    fase = uint8(0);
    sin_rojo = uint16(0);
end

ROJO = 2;
VERDE = 7;

% Reiniciar cuando cambia a verde
if color_sem == VERDE

    fase = uint8(0);
    sin_rojo = uint16(0);

elseif color_sem == ROJO

    sin_rojo = uint16(0);

else

    % Esperar 1.5 segundos antes de
    % considerar terminado el episodio
    if sin_rojo < 45
        sin_rojo = sin_rojo + 1;
    end

    if sin_rojo >= 45
        fase = uint8(0);
    end
end

% Detectar intervencion real del ADAS
if modo == 4 && estado == 2

    fase = uint8(2);

% Avisar al detectar rojo
elseif color_sem == ROJO && fase == 0

    fase = uint8(1);

end

alerta = fase;

end
