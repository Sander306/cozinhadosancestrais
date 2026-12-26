# Modelo de receita do blog

Cada receita é um arquivo `_conteudo/receitas/<slug>.json`. Veja `sopa-de-inhame-com-gengibre.json` como exemplo completo.
Depois de criar ou mudar uma receita, rode na raiz do repositório:

    python _ferramentas/gerar_blog.py

## Campos

| Campo | Obrigatório | O que é |
|---|---|---|
| `slug` | sim | Endereço: `/receitas/<slug>/`. Minúsculas, sem acento, com hífen. |
| `titulo` | sim | Título da página (H1). |
| `titulo_curto` | não | Nome da receita nos cartões e no cartão da receita. |
| `titulo_seo` | não | Título da aba e do Google (até ~60 caracteres). |
| `descricao` | sim | Resumo de 140 a 160 caracteres (aparece no Google). |
| `data` | sim | `AAAA-MM-DD`. Data no futuro = agendada: só entra no site nesse dia. |
| `atualizado` | não | `AAAA-MM-DD` da última revisão. |
| `categoria` | sim | Uma das chaves de `categorias` em `config.json`. |
| `tags` | não | Palavras-chave. |
| `ebook` | não | `coracao`, `mente`, `figado`, `estomago`, `vitalidade` ou `colecao` (padrão). |
| `emoji` | não | Aparece quando ainda não há foto. |
| `imagem`, `imagem_alt` | não | `/receitas/img/<slug>/capa.jpg` (1200×750) e a descrição da foto. |
| `tempo_preparo_min`, `tempo_cozimento_min` | não | Em minutos. |
| `rendimento`, `dificuldade` | não | Texto livre ("4 porções", "Fácil"). |
| `introducao` | não | Lista de parágrafos. |
| `secoes` | não | Lista de `{titulo, paragrafos, itens}`: história, por que esses ingredientes etc. |
| `ingredientes` | sim | Lista de `{grupo, itens}`. Use `grupo` para "Massa", "Recheio"... |
| `modo_preparo` | sim | Lista de `{titulo, texto, imagem}`. |
| `dicas`, `substituicoes`, `erros_comuns` | não | Listas de frases. |
| `conservacao` | não | Texto ou lista de parágrafos. |
| `faq` | não | Lista de `{pergunta, resposta}`. |
| `fontes` | não | Fontes citadas só pelo nome (instituição, autor, obra, ano). |
| `video` | não | `{"youtube_id": "..."}` ou `{"arquivo": "/receitas/img/<slug>/video.mp4"}`. |

Nos textos vale `**negrito**`, `*itálico*` e `[texto](/link-interno/)`.

## Regras de conteúdo (para o AdSense e para o Google)

1. Texto original, com no mínimo ~900 palavras úteis: história do prato, por que os ingredientes, passo a passo detalhado, dicas, erros comuns, conservação e FAQ.
2. Nada de promessa de cura ou tratamento. Usos tradicionais são contados como tradição; dados nutricionais só com fonte (TACO, Embrapa etc.).
3. Informação histórica só quando for confiável; na dúvida, fale de forma geral ou deixe de fora.
4. Uma foto principal própria (gerada ou fotografada), sem marca d'água de terceiros.
5. Sempre ligar a receita a um e-book que combine com o tema.

## Receitas dos e-books (estratégia desde 06/12/2026)

- Campo extra obrigatório: `"origem": {"numero": 43}` (número da receita no e-book) e `ebook` com a chave do livro.
- O site mostra no topo "📖 Receita nº 43 do e-book …" e, no fim, o gancho "Esta é a receita nº 43 … Lá estão outras 49".
- Seção obrigatória em `secoes`: **"O que a ciência diz"**, com estudos reais citados em `fontes` (mínimo 2).
- 2 receitas por dia, às 7h e às 17h (desde 30/12/2026). A pauta (`pauta.json`) tem as 75 liberadas, 15 por e-book.
