# Achados e perdidos da faculdade

Projeto acadêmico de Estruturas de Dados, destinado aos funcionários do setor.
Substitui a consulta manual de uma agenda por cadastro, pesquisa combinada e registro de devolução.
Usa exatamente duas estruturas centrais próprias: árvore binária de busca por data e lista simplesmente encadeada por data.

## Requisitos e execução

- Python 3.10 ou superior (verificado neste ambiente com Python 3.12.3).
- Tkinter/ttk e uma sessão gráfica desktop.
- Somente biblioteca padrão; não há pacotes para instalar com `pip`.
- Sem servidor, banco de dados ou conexão com internet durante o uso.

Na pasta do projeto:

```bash
python3 main.py
```

Comandos curtos para a apresentação:

| Comando | Ação |
| --- | --- |
| `python3 main.py abrir` | Abre a interface (igual a `python3 main.py`) |
| `python3 main.py demo` | Acrescenta os sete exemplos sem repetir o lote |
| `python3 main.py limpar` | Apaga todos os registros após digitar `LIMPAR` |
| `python3 main.py --help` | Mostra a ajuda |

Feche a interface antes de usar `demo` ou `limpar`, pois uma janela aberta mantém sua cópia dos dados em memória.
A limpeza remove cadastros manuais, exemplos e histórico de devoluções, reinicia os códigos em 1 e
permite importar a demonstração novamente. O arquivo `dados/demonstracao.json` permanece intacto.
Também é possível limpar um arquivo de registros inválido, mediante a mesma confirmação explícita.
A limpeza não tem desfazer; faça uma cópia de `dados/registros.json` se quiser preservar os registros.

No Windows, use `py -3 main.py` ou `python main.py`, conforme a instalação.
Os caminhos dos dados são relativos ao arquivo `main.py`, não à pasta atual do terminal.

Verifique o suporte gráfico:

```bash
python3 -m tkinter
```

Se o módulo não existir no Ubuntu/Debian, instale o suporte pelo gerenciador do sistema:

```bash
sudo apt update
sudo apt install python3-tk
```

No Windows/macOS, utilize uma distribuição Python com suporte a Tcl/Tk.
No instalador do Windows, habilite o componente Tcl/Tk, se oferecido.
Em outras distribuições Linux, consulte o pacote de Tkinter correspondente ao Python utilizado.
A instalação pode exigir internet; a aplicação pronta funciona offline.
Tkinter não deve ser instalado por `pip`. Em máquinas sem desktop, os testes de regras funcionam, mas a janela exige display.
Veja as fontes oficiais em [docs/FONTES.md](docs/FONTES.md).

## Uso e dados fictícios

A demonstração é importada pelo terminal, sem botão ou aviso na interface.
Feche o aplicativo antes da importação para evitar que uma instância aberta grave uma cópia antiga da base.
Na pasta do projeto:

```bash
python3 main.py demo
python3 main.py
```

No Windows, troque `python3` por `py -3` ou pelo comando Python utilizado na instalação.
O primeiro comando funciona mesmo sem Tkinter ou sessão gráfica; o segundo abre o aplicativo.
A importação acrescenta os sete exemplos de `dados/demonstracao.json` **mesmo se já houver cadastros**.
Os registros existentes são preservados; os exemplos recebem códigos livres a partir do próximo código da base.
Não é necessário renomear nem apagar `registros.json`.

1. Abra o programa. A primeira aba é **Cadastro de objeto**.
2. Acesse **Consulta e resultados**, escolha **Todos** e clique em **Pesquisar** para ver disponíveis e devolvidos.
3. Para o exemplo da garrafa, escolha **Disponíveis**, informe descrição `garrafa` e cor `azul`, sem período.
4. Selecione uma linha e clique em **Abrir detalhes** para corrigir ou registrar a devolução.
5. Para cadastrar, preencha descrição, categoria e armazenamento. Abra **Informações opcionais** apenas se precisar.

A importação grava o marcador `demonstracao_importada` no JSON. Repetir o comando, inclusive depois de
reiniciar ou editar um exemplo, não duplica os registros. Esse marcador é apenas controle de importação,
não um índice de consulta. Arquivos antigos sem esse campo continuam sendo aceitos, assumindo que a
importação pelo terminal ainda não ocorreu. Se sua base antiga já contém exemplos importados pela interface
anterior, o primeiro comando pode acrescentar outro lote; o marcador não pode identificar esse histórico ausente.

Os exemplos têm entradas de 20 a 25/11/2026, objetos semelhantes, várias entradas no mesmo dia e campos desconhecidos.
Dois exemplos já estão devolvidos. Em uma base inicialmente vazia, os códigos são 1 a 7;
com cadastros anteriores, esses códigos são deslocados. Cadastros novos usam o relógio local do computador.
A primeira importação faz uma cópia das estruturas para permitir desfazer o lote em caso de falha;
se não puder gravar, a base original permanece intacta.

### Atenção às datas

- **Entrada no setor:** data e hora automáticas e fixas. Somente a data dessa entrada organiza a árvore.
- **Encontrado:** data e horário opcionais, corrigíveis, podendo ser anteriores à entrada.
- **Perda:** informação aproximada da pessoa; não é cadastrada nem interpretada como entrada.

O objeto 1 foi encontrado em 21/11 e entrou no setor em 23/11. Uma perda anterior pode exigir busca sem data.
Abra **Mais filtros** para informar categoria, local encontrado ou período.
Os filtros inicial e final se referem à **entrada no setor** e são inclusivos. Apenas um limite também é aceito.
Para uma única data, preencha os dois limites com o mesmo dia.
Datas na interface usam DD/MM/AAAA; horários HH:MM. Internamente são `date`, `datetime` e `time`.
O JSON usa ISO 8601. Textos usam comparação por trecho, sem diferenciar maiúsculas/minúsculas;
acentos continuam significativos. Todos os filtros preenchidos são combinados com **E**.
**Limpar filtros** restaura a consulta de disponíveis, sem período.
O resumo acima dos resultados mostra os critérios da última pesquisa, mesmo com os filtros recolhidos.
Detalhes é habilitada ao abrir um resultado. Confirmações de sucesso aparecem no rodapé, sem caixas extras.
A interface usa o tema nativo do Tkinter, com espaçamento e agrupamento simples, sem cores personalizadas.
As decisões e referências de UX estão em [docs/UX.md](docs/UX.md).

## Organização do código

```text
main.py                       Inicialização, importação pelo terminal e caminhos
achados/modelo.py              Objeto, validação, datas e conversão para JSON
achados/lista.py               NoObjeto e ListaEncadeada: início, fim e próximo
achados/arvore.py              NoData e ArvoreDatas: inserção, localização e intervalo
achados/servico.py             Cadastro, filtros, edição, devolução e demonstração
achados/persistencia.py        Leitura, reconstrução e gravação JSON
achados/interface.py           Três áreas ttk e tabela visual
dados/demonstracao.json        Sete registros fictícios, importação explícita
tests/                        Testes das estruturas, regras, persistência e interface
docs/APRESENTACAO.md           Roteiro de 10 a 15 minutos e perguntas
docs/FONTES.md                 Referências efetivamente consultadas
```

A tabela `ttk.Treeview` apenas exibe os resultados; a árvore acadêmica está em `ArvoreDatas`.
Listas/dicionários nativos são usados para formulários, serialização e resultados temporários.
A organização e as consultas em memória percorrem os nós implementados.

## Estruturas e custos

Exemplo de inserção das datas 23, 20 e 25 de novembro:

```text
                   [23/11]
                   /     \
              [20/11]   [25/11]

20/11: início → [guarda-chuva] → [garrafa vermelha] → fim
23/11: início → [garrafa azul] → [chave] → [garrafa azul devolvida] → fim
25/11: início → [garrafa plástica] → fim
```

Datas iguais compartilham o mesmo nó. Cada nó de lista tem objeto e próximo; a lista guarda início e fim.
O nó de árvore também guarda seu pai, para percorrer sucessores sem recursão ou pilha auxiliar.
Essa referência faz parte da árvore, não constitui uma terceira estrutura central.

Considere `d` datas, `n` objetos, altura `h`, `k` datas no intervalo e `m` objetos nessas datas.
Custos abaixo desconsideram o comprimento dos textos e dos registros serializados:

| Operação | Custo |
| --- | --- |
| Acrescentar objeto ao fim de uma lista | O(1) |
| Localizar código na lista de uma data com `l` objetos | O(l) |
| Localizar/criar data na árvore, sem verificar código global | O(h) |
| Localizar uma data e percorrer sua lista | O(h + l) |
| Consultar intervalo e aplicar filtros | O(h + k + m) |
| Consultar características sem data | O(d + n) |
| Localizar código globalmente para editar/devolver | O(d + n) no pior caso |
| Inserir com verificação global de código duplicado | O(d + n + h) no pior caso |
| Salvar JSON completo | O(d + n) em tempo e O(n) em memória temporária |
| Carregar e reconstruir com verificação de duplicatas | O(n²) no pior caso |

**A árvore não é balanceada:** datas cronológicas podem formar uma cadeia com `h = d`.
Não há garantia de O(log d). A referência ao pai evita estouro de recursão, mas não reduz a altura.
O teste de 1.100 datas demonstra funcionamento nessa configuração; não é uma medição de desempenho.
O JSON é salvo em ordem cronológica; a reconstrução por inserção direta pode degenerar a árvore.
Isso é uma limitação deliberada desta versão didática, sem balanceamento.

Verificar duplicatas também percorre os registros, para dispensar índices adicionais.
Cadastrar, corrigir ou devolver inclui uma gravação completa do JSON: o custo do ponteiro O(1)
não representa o custo total da operação. Textos maiores aumentam o custo de comparação e serialização;
em termos de bytes, ler/escrever o arquivo custa proporcionalmente ao seu tamanho.

## Persistência e segurança contra falhas comuns

O arquivo de trabalho `dados/registros.json` é criado na primeira alteração bem-sucedida e ignorado pelo Git.
O próximo código e o marcador de demonstração ficam salvos. Ao carregar, o código é ajustado para ser maior que todos os códigos existentes.
Os registros nunca são excluídos pela interface.

Arquivo ausente significa primeiro uso. JSON inválido, versão desconhecida, registros inconsistentes ou códigos
repetidos impedem a abertura da aplicação, com mensagem, sem sobrescrever o arquivo.
Faça uma cópia de segurança antes de corrigir manualmente um arquivo com problemas.

Ao alterar registros, o serviço atualiza a memória e tenta salvar. Se a gravação falhar, desfaz a alteração em memória.
A gravação escreve primeiro em `registros.json.tmp` e então substitui o destino no mesmo diretório.
Pode restar um `.tmp` após falha; ele não é carregado como base principal.
Isso reduz arquivos parcialmente gravados, mas não substitui backups nem garante proteção contra perda de energia.

## Testes

```bash
python3 -m unittest discover -v
```

Somente estruturas:

```bash
python3 -m unittest tests.test_estruturas -v
```

Os testes usam diretórios temporários, relógio fixo e falhas de disco simuladas.
Não alteram a base de trabalho. O teste de interface usa Tk real e simula apenas as caixas de mensagem.
Sem display ou Tkinter, esse teste é ignorado com justificativa; as regras continuam sendo verificadas.

A validação inclui campos obrigatórios, data/horário inválidos, limites invertidos, código inexistente,
agrupamento, árvore vazia e degenerada, devolução repetida, leitura/gravação, duplicatas e reinício.
O fluxo gráfico cobre consulta de garrafa azul, correção, devolução e cadastro.
Os testes de terminal verificam importação sem Tkinter, base existente, repetição, limpeza confirmada/cancelada e falhas.
O resultado efetivamente observado nesta entrega está em [docs/VERIFICACAO.md](docs/VERIFICACAO.md).

## Limitações

- Uso local por um funcionário/uma instância por vez; sem controle de gravações concorrentes.
- Árvore não balanceada, consultas sem data lineares e reconstrução potencialmente quadrática.
- JSON completo é regravado; indicado para uma base acadêmica pequena.
- Entrada fixa, sem exclusão pela interface, reabertura de devolução ou auditoria de cada edição.
  A limpeza integral para demonstração existe somente pelo terminal e exige confirmação.
- Sem conta de estudante, login, fotos, integrações ou reconhecimento automático de propriedade.
- Relógio e fuso locais do computador; sem sincronização ou normalização de fuso.
- Testes não substituem experimentar a interface no computador e na resolução usados na apresentação.
