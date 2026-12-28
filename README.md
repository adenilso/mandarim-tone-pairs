# Palavras que diferem nos tons (mandarim)

Jogo de estudo em Vue 2 + Vuetify 2, com as bibliotecas incorporadas ao HTML.
A base contém 1.046 cartões, 317 grupos de pinyin sem tons e 901 pronúncias
distintas. São 580 cartões de leituras presentes na base HSK 2.0 tradicional
(1–5) usada no jogo de vocabulário anterior e 466 cartões complementares.

## Arquivos

- index.html: o jogo completo, inclusive o vocabulário.
- gerar_audio.py: utiliza a CLI edge-tts para gerar os MP3.
- audio_manifest.tsv: uma linha por pronúncia (pinyin e sequência de tons).
- entrada_jogos.json: objeto para o arquivo jogos.json do portal.

## Instalação e uso (Ubuntu)

Descompacte o ZIP e entre na pasta mandarim-tone-pairs. Instale a ferramenta:

    sudo apt install pipx
    pipx ensurepath

Abra um novo terminal depois de executar pipx ensurepath. Em seguida:

    pipx install edge-tts
    edge-tts --list-voices | grep zh-CN

Teste a geração de quatro pronúncias e confira o resultado auditivamente:

    python3 gerar_audio.py --ids ma1 ma2 ma3 ma4

Gere os demais MP3:

    python3 gerar_audio.py

A execução é retomável: arquivos existentes com um cabeçalho MP3 reconhecível
são preservados. A ferramenta tenta novamente após erros temporários e gera os
arquivos de forma atômica, evitando deixar saídas parciais no destino final.
A geração requer acesso à internet e pode sofrer limites do serviço usado
pelo edge-tts. O processamento dos arquivos em sequência pode levar algum tempo.

Outras opções:

    python3 gerar_audio.py --dry-run
    python3 gerar_audio.py --check
    python3 gerar_audio.py --hsk-max 3
    python3 gerar_audio.py --voice zh-CN-YunxiNeural
    python3 gerar_audio.py --ids shi2-jian1 shi2-jian4 --force
    python3 gerar_audio.py --help

O parâmetro --hsk-max filtra as pronúncias que incluem pelo menos uma palavra
nos níveis HSK 1 a N. O filtro no jogo permite por padrão alternativas de
outros níveis, então para uma sessão só com esses MP3 marque também
"Restringir também as alternativas aos níveis selecionados".

## Atenção à pronúncia

A síntese usa o hanzi fornecido na coluna texto do manifesto; a coluna pinyin
informa a pronúncia esperada, mas não força o sintetizador a pronunciá-la.
Em alguns casos o áudio é produzido por um homófono de leitura idêntica,
porque o exercício distingue os tons, não a grafia. Caracteres polifônicos,
palavras isoladas e tons neutros podem receber pronúncia errada.

Há 87 pronúncias marcadas com revisar=1. Por padrão, o script gera somente
as 814 sem alerta especial. Isso não garante que tenham pronúncia perfeita:
confira todos os MP3 antes de usá-los para treinamento auditivo.

No jogo, o filtro "Excluir pronúncias que requerem revisão especial" retira
essas leituras das perguntas e das comparações. Com esse filtro, a geração
padrão cobre as pronúncias utilizadas (desde que os comandos concluam sem falha).

Para gerar também as gravações de revisão:

    python3 gerar_audio.py --include-review

Não presuma que estejam corretas. Por exemplo, gerar 东西 com o mesmo texto
para dōng xi e dōng xī pode resultar na mesma pronúncia. Compare com uma
referência confiável, substitua manualmente o MP3 por uma gravação correta ou
edite a coluna texto de audio_manifest.tsv com um homófono inequívoco e refaça
o arquivo com --ids e --force. O ID e a coluna pinyin_numerico devem permanecer
inalterados. O alerta no HTML continuará visível como precaução.
--check confirma presença e cabeçalho dos arquivos, não a exatidão fonética.
Áudios com alerta omitidos aparecem como faltantes nessa verificação.

## Executar no computador

Para servir os arquivos locais com um servidor HTTP simples:

    python3 -m http.server 8000

Abra http://localhost:8000/ no navegador. Também é possível abrir index.html
diretamente, sujeito às restrições de arquivos locais do navegador. O jogo
continua utilizável com pistas visuais antes da geração dos MP3.

## Publicar no GitHub Pages

Coloque index.html e a pasta audio/ (após gerar e revisar as gravações) na
raiz do repositório mandarim-tone-pairs. O manifesto e o script podem ser
incluídos se desejar. Ative GitHub Pages para a branch e o diretório corretos.
O endereço sugerido é https://adenilso.github.io/mandarim-tone-pairs/.

## Como jogar

- Escolha níveis HSK (cada cartão tem o nível correspondente à sua leitura
  na base usada). Extra significa fora da base HSK 1–5; não é um nível oficial.
- Filtre por quantidade de sílabas, grupo e alertas especiais de revisão.
- Escolha qualquer combinação de pistas Hanzi, Pinyin, Português, áudio → Hanzi,
  áudio → tons e áudio → significado.
- Nas questões auditivas, clique em Ouvir; escolha depois uma das alternativas.
  Só há uma alternativa por padrão tonal, e grafias ou traduções repetidas
  são excluídas. Se o grupo não permite distinção pela grafia/tradução,
  a questão pode ser adaptada para identificar os tons.
- Na resposta, ouça cada uma das leituras ou reproduza o grupo em sequência.
  O controle de velocidade altera a reprodução preservando o tom conforme
  o suporte do navegador. O número 5 representa o tom neutro.
- A escolha objetiva é contabilizada separadamente da autoavaliação. Mostrar
  informações não conta como estudo até selecionar uma avaliação.
- O histórico separa cada grafia e leitura. É mantido em cookies quando
  possível e migra para localStorage caso o navegador/limite dos cookies
  impeça o armazenamento. A sessão é ordenada por 1 × Não lembro +
  3 × Lembro parcialmente + 7 × Lembro + aleatório (0 a 1), em ordem crescente.
- Modo debug mostra a ordem e os valores usados no cálculo.
