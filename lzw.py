from array import array
from itertools import islice

LARGURA = 12
TAMANHO_MAXIMO = 1 << LARGURA  # 4096 entradas
RAIZES = 256


def comprimir(dados, rastro=None): #recebe os bytes originais e devolve a sequencia de codigos

    codigos = array("H")
    if not dados:
        return codigos

    dicionario = {}
    k = RAIZES       # proximo codigo livre
    w = dados[0]     # codigo da palavra atual
    inicio = 0       # posicao onde a palavra atual começa

    for i in range(1, len(dados)):
        s = dados[i]
        chave = (w << 8) | s
        codigo = dicionario.get(chave)

        if codigo is not None:
            w = codigo
            continue

        codigos.append(w)

        if k < TAMANHO_MAXIMO:
            dicionario[chave] = k
            if rastro:
                rastro.passo(dados[inicio:i], w, (k, w, dados[inicio:i + 1]))
            k += 1
        else:
            dicionario.clear()
            k = RAIZES
            if rastro:
                rastro.passo(dados[inicio:i], w)
                rastro.reset()
        w = s
        inicio = i

    codigos.append(w)
    if rastro:
        rastro.passo(dados[inicio:], w)
    return codigos


def descomprimir(codigos, rastro=None): #recebe a sequencia de codigos e devolve os bytes originais
    
    saida = bytearray()
    if not codigos:
        return saida

    vetor = [bytes([b]) for b in range(RAIZES)] #o codigo é o proprio indice no vetor, e len(vetor) faz o papel de k.

    anterior = codigos[0]

    if anterior >= RAIZES:
        raise ValueError("primeiro codigo nao é uma raiz")
    
    p = vetor[anterior]
    saida += p

    if rastro:
        rastro.passo(p, anterior)

    for codigo in islice(codigos, 1, None):

        k = len(vetor)

        if codigo < k:
            x = vetor[codigo]
        elif codigo == k:
            x = p + p[:1]  # caso KwKwK: o codigo ainda não esta no vetor
        else:
            raise ValueError(f"codigo {codigo} inexistente no dicionario")
        saida += x

        if k < TAMANHO_MAXIMO:

            vetor.append(p + x[:1])  #mesma entrada criada pelo codificador
            if rastro:
                rastro.passo(x, codigo, (k, anterior, vetor[k]), codigo == k)
        else:

            del vetor[RAIZES:]  #reset no mesmo passo do codificador
            if rastro:
                rastro.passo(x, codigo)
                rastro.reset()
        p = x
        anterior = codigo

    return saida
