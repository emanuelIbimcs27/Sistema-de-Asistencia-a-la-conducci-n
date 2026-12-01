
function contador = contar_frames(new)
%#codegen

persistent n

if isempty(n)
    n = uint32(0);
end

if new
    n = n + uint32(1);
end

contador = n;

end

