import struct
from array import array

from lzw import LARGURA

CABECALHO = struct.Struct(">4sBBQ")
MAGICO = b"LZW1"
ESTRATEGIA_RESET = 1


def empacotar(codigos): #grava o par de codigos de 12 bits em 3 bytes

    quantidade = len(codigos)
    a = codigos[0::2]
    b = codigos[1::2]
    if quantidade % 2:
        b.append(0)  # completa o ultimo par

    saida = bytearray(3 * len(a))
    saida[0::3] = bytes([x >> 4 for x in a])
    saida[1::3] = bytes([((x & 0x0F) << 4) | (y >> 8) for x, y in zip(a, b)])
    saida[2::3] = bytes([y & 0xFF for y in b])

    if quantidade % 2:
        del saida[-1] #o ultimo codigo sozinho ocupa só 2 bytes
    return bytes(saida)


def desempacotar(corpo):

    resto = len(corpo) % 3

    if resto == 1 or (resto == 2 and corpo[-1] & 0x0F):

        raise ValueError("area de codigos truncada ou corrompida")
    
    if resto == 2:

        corpo += b"\x00"

    meio = corpo[1::3]

    codigos = array("H", bytes(len(meio) * 4))
    
    codigos[0::2] = array("H", [(x << 4) | (y >> 4) for x, y in zip(corpo[0::3], meio)])

    codigos[1::2] = array("H", [((y & 0x0F) << 8) | z for y, z in zip(meio, corpo[2::3])])

    if resto == 2:
        del codigos[-1] #descarta o codigo formado so por preenchimento
    return codigos


def montar(tamanho_original, codigos):
    
    cabecalho = CABECALHO.pack(MAGICO, LARGURA, ESTRATEGIA_RESET, tamanho_original)
    
    return cabecalho + empacotar(codigos)


def abrir(conteudo): #valida o cabecalho e devolve
    
    if len(conteudo) < CABECALHO.size:

        raise ValueError("arquivo menor que o cabeçalho")
    
    magico, largura, estrategia, tamanho = CABECALHO.unpack_from(conteudo)

    if magico != MAGICO:

        raise ValueError("identificador de formato inválido")
    
    if largura != LARGURA or estrategia != ESTRATEGIA_RESET:

        raise ValueError("parâmetros do cabeçalho não suportados")
    
    return tamanho, desempacotar(conteudo[CABECALHO.size:])
