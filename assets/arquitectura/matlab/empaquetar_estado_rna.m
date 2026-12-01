function vector_estado = empaquetar_estado_rna(modo, estado)
%#codegen

% Vector de estados de senalamientos:
% Posicion 1 = ALTO
% Posicion 2 = CEDA EL PASO
% Posicion 3 = GLORIETA
%
% Estados:
% 0 = Libre
% 2 = Intervencion
% 3 = Salida

vector_estado = zeros(3, 1, 'uint8');

modo = double(modo(1));
estado = uint8(estado(1));

switch modo

    case 1
        % ALTO
        vector_estado(1) = estado;

    case 2
        % CEDA EL PASO
        vector_estado(2) = estado;

    case 3
        % GLORIETA
        vector_estado(3) = estado;

    otherwise
        % Ningun senalamiento activo
        vector_estado(:) = uint8(0);

end

end