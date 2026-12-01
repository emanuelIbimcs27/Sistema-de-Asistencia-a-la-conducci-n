
function [boton4, numero, botones12] = detectar_boton4(u)
%#codegen
% u: vector de 32 botones del Host Game Controller
%
% boton4: 1 si esta presionado, 0 si esta suelto
% numero: primer boton activo
% botones12: primeros 12 botones para diagnostico

boton4 = 0;
numero = 0;
botones12 = zeros(12,1);

for i = 1:12
    botones12(i) = double(u(i) ~= 0);

    if botones12(i) == 1 && numero == 0
        numero = i;
    end
end

% Detectar boton numero 4
boton4 = botones12(4);

end
