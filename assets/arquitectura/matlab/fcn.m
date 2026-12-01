function [packet, seq_out] = fcn(dist, head, quality)
%#codegen
% Empaquetado LiDAR para Python
% Entrada: 360 puntos por escaneo
% Salida: uint8[4332x1]
% seq_out: secuencia de este paquete -> entrada seq_scan de ekf_fusion

persistent sequence

if isempty(sequence)
    sequence = uint32(0);
end

% Contador de escaneos
sequence = sequence + uint32(1);

% Cantidad fija de puntos
N = uint32(360);

% Paquete TCP fijo
packet = zeros(4332,1,'uint8');

% Cabecera ASCII: LICP
packet(1) = uint8(76); % L
packet(2) = uint8(73); % I
packet(3) = uint8(67); % C
packet(4) = uint8(80); % P

% Secuencia: uint32 little-endian
for k = 0:3
    packet(5+k) = uint8(bitand( ...
        bitshift(sequence,-8*k),uint32(255)));
end

% Cantidad de puntos: uint32 little-endian
for k = 0:3
    packet(9+k) = uint8(bitand( ...
        bitshift(N,-8*k),uint32(255)));
end

% Distancias, angulos y calidades
% Cada medicion ocupa 4 bytes float32

for i = 1:360

    % Distancia
    d = typecast(single(dist(i)),'uint32');

    % Angulo
    h = typecast(single(head(i)),'uint32');

    % Calidad
    q = typecast(single(quality(i)),'uint32');

    for k = 0:3

        packet(12+(i-1)*4+k+1) = uint8( ...
            bitand(bitshift(d,-8*k),uint32(255)));

        packet(1452+(i-1)*4+k+1) = uint8( ...
            bitand(bitshift(h,-8*k),uint32(255)));

        packet(2892+(i-1)*4+k+1) = uint8( ...
            bitand(bitshift(q,-8*k),uint32(255)));

    end
end

seq_out = double(sequence);

end