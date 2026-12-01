function n = contar_pulsos(boton)
% Cuenta cuántas veces se ha presionado el botón (flancos de subida).
% Se manda el contador, no el botón, para que Python nunca pierda un pulso.
persistent prev cnt
if isempty(prev)
    prev = 0; cnt = 0;
end
if boton > 0.5 && prev < 0.5
    cnt = cnt + 1;
end
prev = double(boton > 0.5);
n = cnt;
end