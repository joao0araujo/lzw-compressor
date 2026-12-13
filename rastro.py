#impressao do passo a passo no modo --debug

def texto(dados): # mostra bytes não imprimiveis no formato \\xNN
    return "".join(chr(b) if 32 <= b < 127 else f"\\x{b:02x}" for b in dados)


class Rastro:

    def __init__(self, verbo):

        self.numero = 0
        print(f"passo\tstring\t{verbo}\tnova entrada")

    def passo(self, string, codigo, entrada=None, kwkwk=False): # entrada é a tupla (indice, codigo do prefixo, palavra completa)

        self.numero += 1
        nova = "-"

        if entrada:
            indice, prefixo, palavra = entrada
            sufixo = texto(palavra[-1:])
            nova = f"{indice} = ({prefixo}, '{sufixo}') \"{texto(palavra)}\""

        aviso = "  [caso KwKwK]" if kwkwk else ""
        print(f"{self.numero}\t{texto(string)}\t{codigo}\t{nova}{aviso}")

    def reset(self):
        print("*** dicionário cheio: reset (restam as raízes 0 a 255) ***")
