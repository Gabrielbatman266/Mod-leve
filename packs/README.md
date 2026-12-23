# Pacotes de personagem

O jogo baixa esta pasta pelo botão **Baixar novos** (Mod Leve > Criar herói). Para adicionar um herói:

1. Crie `packs/nome-do-pacote/` com `pack.txt`, `hero.png` (folha com os quadros) e `gun.png` (arma apontando para a direita).
2. Acrescente `nome-do-pacote` em `index.txt`.

Opcionais: `fx.png` (efeitos de bala, disparo, aura e rastro) e `portrait.png` (retrato da tela de seleção). O script `tools/gera_efeitos.py` mostra como os três primeiros foram desenhados.

Use só imagens de licença livre (CC0, por exemplo) ou desenhadas por você, e anote a origem em `credito`.
O nome da pasta aceita letras minúsculas, números e hífen. Cada PNG pode ter até 1 MB e 2048 px de lado.

## Armas

`tipo` escolhe o funcionamento e `mec` os números dele:

- `combo`: cortes em volta do herói e, no último golpe, uma onda. Números: `alcance`, `tamanho`, `golpe3`, `petalas`, `petala_golpe`, `iaido`, `ondas`, `roda`.
- `selo`: selos que ficam parados e atiram. Números: `selos`, `duracao`, `cadencia`, `orbes`, `explosao`, `orbita`, `meteoro`.
- `bumerangue`: vai e volta. Números: `alcance`, `estilhacos`, `devolve`, `orbita`, `rastro`, `espelho`.
- `almas`: levanta os mortos. Números: `corpos` (acertos por morto), `exercito` (mortos ao mesmo tempo), `duracao`, `forca`, `cadencia`, `passo`, `atravessa`, `almas` (chance de soltar alma). Com `monstros=1` o morto usa o desenho do inimigo mais próximo, recolorido na hora; com `monstros=0` usa o desenho do pacote. `mutante=1` junta tudo em um gigante e `foice=1` troca a adaga por uma foice que gira.
- `florada`: quatro tiros em ciclo (duas rajadas, um pólen que junta os inimigos e um chicote que os traz) e uma transformação. Quando o chicote passa com um pólen aberto, nasce ali uma explosão extra (`desenho` 9). Números: `constelacao` (dano dela), `petalas` (por rajada), `raio`, `forca` e `polen` (tamanho, puxão e segundos do pólen), `polens` (extras), `explosao`, `alcance`, `aperto` e `chicotes` (do chicote), `carga` (acertos para transformar), `duracao`, `flores` (inimigos atingidos por vez no jardim) e `redemoinhos`. Quem tem muita vida é puxado mais devagar, e chefes quase não saem do lugar.
- `torreta`: o primeiro de cada cinco tiros é uma planta que cai e vira torreta; os outros são rebites. Os tipos se revezam: Agulheira, Morteiro e Farol. Números: `torretas` (ao mesmo tempo), `duracao`, `cadencia`, `bombas` e `raio` (Morteiro), `alcance` e `giro` (feixe do Farol), `atravessa` (rebites), `explode=1` (explosão ao sair), `orbita=1` (voam em volta do herói) e `raios=1` (cerca elétrica). No limite, a planta troca a torreta que ficou longe ou conserta a mais antiga. `desenho` 2 tem 5 direções (de cima para baixo) com 3 quadros cada; 3 tem 4 quadros parado e 4 atirando; 4 tem 8 direções da luz; 10 a 12 são as torretas nascendo. Bala solta usa o 0.

Todos aceitam `dano`, `intervalo`, `pente`, `recarga`, `tiros`, `abertura`, `velocidade`, `empurrao`, `perfurar` e `tamanho`.

Aparência: `desenho=tipo;linha,quadros;ms;volta` anima cada golpe, `fantasma` deixa cópias para trás e `fim` toca ao acabar. As linhas são as do `fx.png`.

`melhoria=Nome;Texto;campo*1.3,campo+1` vai até o nível 5. `evolucao=Nome;Texto;campo=1;coluna:linha` (três por arma) aparece na tela de evolução do jogo com o ícone indicado.

`habilidade=Nome;Texto;contas` (a partir da versão 18) é uma carta própria do herói. As cartas entram no sorteio de habilidades do jogo no lugar das do herói que emprestou o poder. Além dos números da arma, as contas aceitam `heroi_vida+1`, `heroi_passo+0.12` e `heroi_invoc+0.2`. Os ícones ficam em `icones.png` (48x48, na mesma ordem, feito por `tools/gera_icones.py`). `sem_fogo=1` tira o fogo do poder emprestado.

Os heróis são desenhados por `tools/gera_herois.py` (corpo e retrato), as armas e efeitos por `tools/gera_efeitos.py` e as habilidades por `tools/gera_habilidades.py`. Morvan, Akin e Ravi têm um script só deles: `tools/gera_necromante.py`, `tools/gera_guardiao.py` e `tools/gera_engenheiro.py`.

## Visual das evoluções

`gun-0.png` a `gun-2.png` são as armas evoluídas e `fx-0.png` a `fx-2.png` os efeitos delas, com as mesmas linhas do `fx.png`. Se faltar um, vale o normal. Depois de mudar qualquer coisa aqui, rode `tools/lista.sh`.

## Equilíbrio

Referência do jogo: inimigos têm 24 de vida até os 2 min, 30 até os 6, 60 a 80 até os 10 e 400 a 600 depois. As armas iniciais dão de 10 a 20 por acerto. Uma arma nova deve começar entre a Espingarda e a Espada, ganhar uns 50% com a evolução e chegar a 3 ou 4 vezes o inicial com tudo no nível 5. As melhorias multiplicam entre si, então cada uma deve ser pequena (5% a 10%). `devolve` é o máximo de munição que o bumerangue devolve por pente.

## Transformação

Só no tipo `florada`. `parado2`, `andar2`, `atirar2` e `fx_aura2` trocam o corpo e a aura enquanto ela dura. `medidor=16` diz a linha do `fx.png` com os 6 quadros da carga (de vazia a cheia). `jardim=largura,altura;ppu;colunas,quadros;ms` descreve o `jardim.png`, o desenho que cobre a tela. Em `desenho`, o tipo 7 é a explosão da troca e o 8 as pétalas perto da câmera.

`deus=largura,altura;ppu` troca o corpo do herói quando a arma dele evolui: `hero-0.png`, `hero-1.png` e `hero-2.png`, uma folha por evolução, com os mesmos quadros (`parado`, `andar`...) do `hero.png` em outro tamanho. O meio do quadro fica no mesmo lugar do corpo normal.

`nome_v16=` no lugar de `nome=` esconde o herói nas versões do mod anteriores à 16. Use quando o pacote precisar de algo que só existe a partir de uma versão.

## Habilidades

`hab.png` (feito por `tools/gera_habilidades.py`) tem o visual das habilidades. `hab=Yuki;0,4;55` troca o desenho da habilidade da Yuki, só para este herói, pela linha 0 com 4 quadros de 55 ms. Sufixos da Hina: `.clone`, `.golpe`, `.dash`, `.pista`, `.icone`, `.rastro` (cores).

## Upgrades do jogo

Balas, tamanho, velocidade, cadência, ricochete e perfuração valem para todos os tipos: `selo` soma mais selos ativos por bala, `combo` cobre os lados e as costas, `bumerangue` abre em leque. `almas` levanta mais mortos ao mesmo tempo. Ricochete e perfuração contam para orbes, pétalas e estilhaços.

Balas soltas por melhorias do jogo (por exemplo, as que saem ao recarregar) não viram golpe da arma: voam retas com o desenho pequeno dela.

`giro=0,4` diz que esses tipos de `desenho` já vêm girando quadro a quadro: o programa não gira por cima (evita pixel torto) e só espelha quando vai para a esquerda. Um `desenho` com mais de 8 quadros continua na linha de baixo da folha. No `bumerangue`, o tipo 4 é a versão pequena usada nas balas soltas.
