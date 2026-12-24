# Mapas

Dois mapas novos, escolhidos no botão no alto da tela inicial ou em **MOD > Mapas**: **Vale das Cerejeiras** (`cerejeiras`) e **Oásis de Cristal** (`oasis`). O mundo é sorteado a cada partida e não tem fim. Cada mapa tem uma área clara e uma sombria.

## Origem dos desenhos

Os desenhos vêm do **Ninja Adventure Asset Pack**, de **Pixel-Boy** e **AAA**: <https://pixel-boy.itch.io/ninja-adventure-asset-pack>

- Licença: [Creative Commons Zero v1.0 Universal (CC0)](https://creativecommons.org/publicdomain/zero/1.0/). Pode copiar, mudar e redistribuir, sem obrigação de crédito. A licença foi conferida na página do pacote em 2026-12-23.
- Cópia usada: <https://gitlab.com/snowfoxdev/ninja_adventure>, que reúne parte do pacote. A pasta `custom` dela não foi usada, porque não é do pacote original.
- O que mudou: recorte, cor (principalmente nas áreas sombrias) e tamanho (dobrado com Scale2x).

Arquivos do pacote que foram usados: `TilesetNature`, `TilesetFloor`, `TilesetFloorDetail`, `TilesetHouse`, `TilesetElement`, `TilesetVillageAbandoned`, `TilesetDesert`, `tileset_camp`, `LittleTreasureChest` e `BigTreasureChest`.

O contorno dos lagos, as clareiras, a divisa entre as áreas, o fogo, as luzes, a névoa, a seta e as partículas são desenhados por `tools/gera_mapas.py`.

## Arquivos de cada mapa

- `chao.png`: 32 quadrados de 16 x 16 unidades do jogo. Os 14 primeiros são as divisas, os 11 seguintes são claros e os 7 últimos, sombrios.
- `coisas.png`: todas as coisas em uma folha só.
- `capa.png`: a foto que aparece na escolha de mapa da tela inicial.
- `mapa.txt`: nomes, cenas e regras. A parte depois de `# recortes` é escrita pelo script; o resto é feito à mão.

Para refazer as imagens: `python3 tools/gera_mapas.py <pasta do pacote>`.

## mapa.txt

- `cena=luz;4;9;casa@-3.6,1 poco@0,-1.2`: uma cena da área clara, no chão claro 4, com peso 9 no sorteio. Depois vêm as coisas e a posição do pé de cada uma, em unidades a partir do meio do quadrado (de -8 a 8). Na área sombria, o número do chão vai de 25 a 31.
- `solto=luz;.46;cerejeira:9,moita:9`: o que nasce fora das cenas, com a chance em cada espaço de 4 unidades e o peso de cada coisa.
- `solido=nome,largura,altura`: base da coisa (metade da largura e da altura), usada na sombra e no alcance. `lago=` diz onde fica a água, para nada nascer nela. Desde a versão 21, nada barra o herói.
- `altar`, `fonte`, `fogo`, `brilho` e `sem_sombra`: listas do que tem função ou luz.
- `veu=cor,força`: a cor que cobre a área sombria. Ela fica abaixo dos inimigos, que continuam visíveis.

`bau`, `bau_ouro` e `bau_sombrio` são sempre baús. Nem todos aparecem: a chance de cada tipo está em `makeChunk`, no `jni/mapas.h`.
