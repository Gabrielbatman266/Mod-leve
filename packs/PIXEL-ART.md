# Como desenhar bem os heróis

Regras tiradas de guias de pixel art e já embutidas em `tools/pixel.py`. Exemplo completo: `tools/gera_deuses.py`.

1. **Silhueta primeiro.** O personagem tem que ser reconhecido só pela sombra. Cabelo e capa em poucas formas grandes.
2. **Blocos, não pontos.** Pixels da mesma cor ficam juntos. Um pixel sozinho parece sujeira; só vale em olho, joia ou estrela.
3. **Uma luz só.** A sombra fica sempre do mesmo lado. Escurecer toda a volta deixa a forma parecendo almofada.
4. **Três tons por material, mudando a cor junto com o brilho.** Sombra puxa para o roxo ou vermelho, luz puxa para o amarelo.
5. **O rosto é o ponto mais claro da leitura.** Sombra embaixo do queixo, olhos com sobrancelha, nada de enfeite na pele.
6. **O fundo não disputa com o corpo.** Asas, sol e aura têm menos detalhe que o herói, e um contorno escuro separa os dois.
7. **Contorno colorido e escuro**, nunca preto puro. Brilho em volta só na transformação.
8. **Pose com atitude.** Mão na cintura, uma perna dobrada, corpo inclinado ao correr. Nada de boneco reto.
9. **Não gire peças pequenas quadro a quadro:** cria serrilhado. Faça crescer e encolher.
10. **Um tamanho de pixel só.** Use o mesmo `ppu` (32) no corpo normal e no evoluído.

`confere()` conta cores, pontos soltos e transparência pela metade, e escreve REVER quando passa do limite. Ela não substitui olhar o desenho ampliado e no tamanho real.

Fontes: [The Pixel Art Tutorial, no Pixel Joint (cópia)](https://gwern.net/doc/www/pixeljoint.com/ddfba8b00ecdc232df4936b61575ca99d5aba345.html), [Arne, androidarts](https://www.androidarts.com/pixtut/pixelart.htm), [8 dicas para personagens, Innkeep](https://www.moddb.com/games/innkeep/tutorials/eight-ways-to-improve-your-pixel-art-characters), [Slynyrd, Tiny Pixels](https://www.slynyrd.com/blog/2023/11/26/pixelblog-47-tiny-pixels), [pixel-art-studio](https://github.com/Gamezxz/pixel-art-studio), [codixel](https://github.com/mankidev/codixel), [spritefx](https://github.com/HoangLong256/spritefx). Só as ideias foram usadas; nenhum código ou desenho foi copiado.
