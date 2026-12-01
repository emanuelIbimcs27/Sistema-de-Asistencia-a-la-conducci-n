function contador = contar_enviados(sent)
%#codegen

persistent n

if isempty(n)
    n = uint32(0);
end

if sent
    n = n + uint32(1);
end

contador = n;
end