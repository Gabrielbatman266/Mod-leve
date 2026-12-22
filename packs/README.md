# Pacotes de personagem

O jogo baixa esta pasta pelo botão **Baixar novos** (Mod Leve > Criar herói). Para adicionar um herói:

1. Crie `packs/nome-do-pacote/` com `pack.txt`, `hero.png` (folha com os quadros) e `gun.png` (arma apontando para a direita).
2. Acrescente `nome-do-pacote` em `index.txt`.

Opcionais: `fx.png` (efeitos de bala, disparo, aura e rastro) e `portrait.png` (retrato da tela de seleção). O script `tools/gera_efeitos.py` mostra como os três primeiros foram desenhados.

Use só imagens de licença livre (CC0, por exemplo) ou desenhadas por você, e anote a origem em `credito`.
O nome da pasta aceita letras minúsculas, números e hífen. Cada PNG pode ter até 1 MB e 2048 px de lado.

`upgrade=Nome;Texto;campo;valor` aceita os campos `dano` e `intervalo` (multiplicam), `tiros`, `pente`, `perfurar` e `ricochete` (somam).

Os três primeiros pacotes usam sprites do [Ninja Adventure](https://pixel-boy.itch.io/ninja-adventure-asset-pack), de pixel-boy e AAA, licença CC0.
