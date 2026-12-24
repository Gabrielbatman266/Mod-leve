# Mod Leve

Mod menu para **20 Minutes Till Dawn 6.9** (Android, arm64). Mexe só na partida: não altera moedas, compras nem desbloqueios.

## Instalar pelo celular (MT Manager)

1. Guarde uma cópia do APK original.
2. No MT Manager, abra o APK e entre em `lib/arm64-v8a/`.
3. Substitua o `libil2cpp.so` pelo do pacote e adicione o `libmodleve.so` na mesma pasta.
4. Confirme a atualização do APK com a opção de assinar ligada.
5. Desinstale o jogo atual e instale o novo. **Desinstalar apaga o progresso salvo no aparelho.**

## Instalar pelo PC (Python 3.6 ou mais novo)

    python monta_apk.py jogo.apk jogo-mod.apk

Com `--separado` no fim, o mod vira outro app (nome "MOD 20 Min Till Dawn") e fica instalado ao lado do original, com progresso próprio.

Depois assine o `jogo-mod.apk` (uber-apk-signer, por exemplo).

## Usar

Abra o jogo, espere alguns segundos e toque no botão **MOD** (dá para arrastar). Os controles valem durante a partida.
Tocar no número de um controle volta ele ao normal. Os ajustes ficam salvos ao fechar o jogo, menos **Congelar o relógio**.

### Contorno e cores nos inimigos

A partir da versão 19, os inimigos têm contorno branco e uma cor por espécie, e os tiros deles ficam vermelhos com contorno branco. Vem ligado; para desligar, use **Partida > Contorno branco e cores nos inimigos**. Embaixo do nome aparece quantos estão marcados na hora.

### Fusões

Em **Armas > Fundidas** há 12 armas prontas; em **Criar fusão** dá para juntar duas armas quaisquer. Os dois modelos aparecem na mão e o tipo de bala alterna a cada tiro.

### Criar herói

Três espaços com nome, aparência, cor, arma inicial e quantos poderes quiser. O herói ativo entra sozinho em toda partida.

### Tudo liberado

Na tela inicial, o mod libera no save do aparelho os heróis, armas e runas que o jogo vende por almas. A loja não é alterada. Sem `--separado`, isso vale para o seu save principal.

### Heróis novos

Eles aparecem na tela de seleção do jogo, com retrato e efeitos próprios.

Cada arma nova tem funcionamento próprio, cinco upgrades e três evoluções (na tela de evolução do jogo ou em **Armas > Novas**):

- **Kenji, Lâmina do Horizonte**: combo de dois cortes e uma onda.
- **Tomo, Grimório Antigo**: selos no chão que atiram sozinhos.
- **Rin, Machado Glacial**: machado que vai, volta e devolve um arremesso por pente.
- **Morvan, Adaga do Coveiro**: necromante. A cada alguns acertos, um inimigo volta dos mortos e luta por ele, usando o desenho do próprio monstro recolorido na hora, no celular.

- **Akin, Leque das Galáxias** (a partir da versão 16): rajadas de energia, uma galáxia amarela que atrai os inimigos para um ponto e um cometa rosa que os puxa até ele. Os dois juntos formam uma constelação que floresce no chão. Os acertos acendem uma flor; cheia, ele se transforma e uma nebulosa rosa cobre a tela.

- **Ravi, Compasso do Faroleiro** (a partir da versão 17): engenheiro. A cada cinco tiros, uma torreta nasce do chão e luta sozinha: Agulheira, Morteiro ou Farol. O avião de papel dele solta bombas, conserta e acelera as torretas por onde passa, e os upgrades de invocação do jogo (dano e rapidez) valem para elas e para os mortos do Morvan (versão 18). Evoluído, ele muda de corpo e as torretas mudam junto: pesadas, voadoras ou ligadas por raios.

Desde a versão 18, cada herói novo tem cinco habilidades próprias, com ícone, no sorteio do jogo.

O Akin e o Ravi vão dentro do `libmodleve.so` (veja `build.sh`), então aparecem mesmo sem internet. Quando estiverem na `main`, vale a cópia de lá.

### Mapas

A partir da versão 20, no botão no alto da tela inicial (versão 21) ou em **MOD > Mapas** dá para trocar a fase por um de dois mapas novos, na hora e também no meio da partida:

- **Vale das Cerejeiras**: campo florido com vilas, lagos e santuários. No meio dele fica o Bosque Sombrio.
- **Oásis de Cristal**: deserto com cidades de cúpulas, feiras e oásis. No meio dele fica o Vale dos Cristais.

O mundo é sorteado a cada partida. Baú comum dá vida ou um bônus de 15 segundos, o dourado dá 1 nível e o sombrio dá um upgrade sorteado. Poço cura, santuário dá uma bênção e fogueira deixa o herói mais rápido por 40 segundos. Uma seta amarela aponta o baú mais perto. Nada barra o herói: ele passa por tudo, e o que cobre ele fica transparente. Nesses mapas, a borda escura da visão fica fora da tela.

Os desenhos são do Ninja Adventure Asset Pack, de Pixel-Boy e AAA (CC0). Veja `mapas/README.md`.

A pasta `packs/` tem personagens com arma, efeitos e upgrades próprios, que o jogo baixa sozinho. Veja `packs/README.md` para criar outros.

### Atualização automática

Ao abrir o jogo, o mod procura versão nova em `update/`, confere a assinatura e baixa. Ela entra na próxima vez que o jogo abrir. Se fechar 3 vezes seguidas, o mod volta sozinho para a versão do APK. Para publicar, use `tools/publica.sh`.

## Se der problema

- O jogo fecha ao abrir: teste o APK original reassinado, sem o mod. Se também fechar, é a proteção do APK.
- O botão não aparece: `adb logcat -s ModLeve`.
- O menu diz "Não encontrei": a versão do jogo é diferente da 6.9.

## Código

- `jni/main.cpp`: acha as classes do jogo pelo nome e chama as funções dele uma vez por quadro.
- `jni/mapas.h`: os mapas novos (mundo sorteado, baús, partículas e camadas).
- `java/com/modleve/Menu.java`: o menu, embutido no `.so`.
- `tools/monta_apk.py`: liga o mod ao `libil2cpp.so` e monta o APK.
- `tools/verifica_dump.py`: confere os nomes usados com um dump do Cpp2IL.
