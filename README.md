# Compressor LZW

Mata54 - EDA2

Professor: George Lima

Equipe: João Vitor Conceição Araújo e Paulo Ferreira De Castro Filho

Data de entrega: 13/12/2026

## Compilação e execução

Requer o Python 3.12 e deve ser executado no linux. 

Na raiz do projeto:

Se necessário, crie antes os arquivos de teste, na raiz do projeto:

```sh
cp lzw.py dados.txt
printf 'ABABABA' > teste.txt
```

Depois, compile e execute:

```sh
make
./lzw_tool --com dados.txt dados.lzw
./lzw_tool --desc dados.lzw dados_restaurado.txt
cmp dados.txt dados_restaurado.txt
./lzw_tool --debug --com teste.txt teste.lzw
./lzw_tool --debug --desc teste.lzw teste_restaurado.txt
```

O `make` apenas dá permissão de execução ao `lzw_tool`.

Em caso de erro, a mensagem vai para `stderr`, o código de retorno é diferente
de zero (2 para uso incorreto, 1 para erro de arquivo ou de formato) e, se o
erro for de leitura ou de formato, o arquivo de saída não é criado.


### Em caso de uso no Windows:

<details>
<summary><strong>Execução no Windows</strong></summary>

Requer o Python 3.12 instalado. Não é necessário usar o `make`.

Abra o PowerShell na raiz do projeto e, se necessário, crie os arquivos de teste:

```powershell
cp lzw.py dados.txt
"ABABABA" | Out-File -Encoding ascii -NoNewline teste.txt
```

Depois, execute:

```powershell
python lzw_tool --com dados.txt dados.lzw
python lzw_tool --desc dados.lzw dados_restaurado.txt
fc.exe /b dados.txt dados_restaurado.txt
python lzw_tool --debug --com teste.txt teste.lzw
python lzw_tool --debug --desc teste.lzw teste_restaurado.txt
```

O `fc.exe` deve informar que não encontrou diferenças. Se o comando `python`
não for reconhecido, use `py` no lugar.

</details>


## Organização do código

| Arquivo | Conteúdo |
|---|---|
| `lzw_tool` | linha de comando, leitura e escrita de arquivos, erros |
| `lzw.py` | algoritmos de compressão e descompressão |
| `formato.py` | cabeçalho e empacotamento de bits |
| `rastro.py` | saída do modo `--debug` |

## Versão implementada

Largura fixa de **12 bits**: até 4096 entradas (0 a 4095). As entradas 0 a 255
são as raízes (um byte cada) e os códigos novos começam em 256.

## Estruturas de dados

**Compressão: tabela hash** (`dict` do Python). Cada entrada é identificada pelo
par (código do prefixo, byte sufixo), guardado em um único inteiro:
`chave = (prefixo << 8) | sufixo`. Como o byte ocupa exatamente os 8 bits de
baixo, dois pares diferentes nunca geram a mesma chave. A busca e a inserção
custam O(1) esperado, seja qual for o tamanho da palavra.

**Descompressão: vetor** (`list`) indexado diretamente pelo código, com acesso
O(1). Cada posição guarda a sequência de bytes da palavra. Com no máximo 4096
entradas o consumo de memória é pequeno, e isso evita percorrer em Python a
cadeia de prefixos byte a byte.

**Caso KwKwK:** quando o código lido é igual ao próximo índice livre, a palavra
é a anterior seguida do seu próprio primeiro byte (`p + p[0]`).

## Dicionário cheio: reset

Quando há uma falha de busca e o dicionário já tem 4096 entradas, o codificador
emite o código atual, apaga as entradas aprendidas (mantendo as raízes) e não
insere o novo par. O decodificador faz o mesmo no mesmo passo: ao decodificar um
código com o vetor cheio, volta às raízes sem inserir. Por isso não é necessário
um código especial de limpeza.

## Formato do arquivo comprimido

Cabeçalho de 14 bytes, inteiros em *big-endian*:

| Posição | Tamanho | Campo |
|---|---|---|
| 0 | 4 | identificador `LZW1` (ASCII) |
| 4 | 1 | largura dos códigos (12) |
| 5 | 1 | estratégia de dicionário cheio (1 = reset) |
| 6 | 8 | tamanho do arquivo original em bytes |

Em seguida vêm os códigos, **do bit mais significativo para o menos
significativo** (MSB first). Dois códigos `a` e `b` ocupam 3 bytes:

```
byte 0 = a >> 4
byte 1 = ((a & 0x0F) << 4) | (b >> 8)
byte 2 = b & 0xFF
```

**Término:** os códigos vão até o fim do arquivo. Se a quantidade for ímpar, o
último ocupa 2 bytes, com os 4 bits finais iguais a zero. Um arquivo original
vazio gera apenas o cabeçalho.

**Validação:** são rejeitados cabeçalho inválido, sobra de 1 byte na área de
códigos, preenchimento diferente de zero, código inexistente e tamanho
restaurado diferente do registrado. O formato não tem *checksum*, então uma
alteração de bits que preserve essas condições não é detectada.

## Taxas de compressão
 
Taxa = tamanho comprimido / tamanho original (menor que 1 significa redução).
 
| Categoria | Arquivo | Original (bytes) | Comprimido (bytes) | Taxa |
|---|---|---|---|---|
| Texto | texto  em .md generico | 11.741 | 6.650 | 0,566 |
| Código-fonte | fontes Python deste projeto | 7.502 | 4.216 | 0,562 |
| BMP | pagina de documento em imagem | 571.590 | 34.447 | 0,060 |
| BMP | foto de um copo, 600x400 | 720.054 | 838.063 | 1,164 |
| JPG | a mesma foto em JPG | 72.326 | 104.074 | 1,439 |
| PDF | documento de 2 páginas | 33.639 | 46.571 | 1,384 |
| ZIP | texto, código e PDF compactados | 38.877 | 56.495 | 1,453 |
| Vazio | arquivo sem conteúdo | 0 | 14 | não se aplica |
| 1 byte | letra "A" | 1 | 16 | 16,000 |
| Byte repetido | 1.000.000 de letras "A" | 1.000.000 | 2.135 | 0,002 |
| Grande | código-fonte Python | 20.000.000 | 9.030.796 | 0,452 |
| Grande | bytes aleatórios | 20.000.000 | 29.165.164 | 1,458 |
 
**Comentários.** Texto, código e a imagem de documento diminuem porque repetem
sequências de bytes. A imagem de documento tem grandes áreas de uma só cor e
por isso é a que mais reduz entre os arquivos reais. A foto em BMP cresce:
apesar de não ser compactada, o ruído entre pixels vizinhos gera poucas
sequências repetidas, e 12 bits não bastam para compensar. JPG, PDF, ZIP e
dados aleatórios também crescem, até perto de 1,5 vez, pois cada código de
12 bits representa pouco mais de 1 byte. Nos arquivos muito pequenos o
cabeçalho domina o tamanho.
 
## Tempo de execução
 
Nos arquivos de 20.000.000 de bytes, a maior medição foi de 4,2 s para
comprimir e 3,1 s para descomprimir (bytes aleatórios, Python 3.12), abaixo do
limite de 60 s. Os tempos variam conforme a máquina.
