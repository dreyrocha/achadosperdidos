# Material de apoio — Achados e perdidos

Roteiro de aproximadamente 13 minutos, seguido de até cinco minutos de perguntas.
Pode ser apresentado diretamente em Markdown. Todos os integrantes devem ensaiar o fluxo completo.

## 1. Problema e relevância — 1 minuto

**Situação atual:** funcionários anotam objetos em uma agenda física. Quem procura não sabe o dia exato da perda,
obrigando o setor a ler registros de vários dias.

**Público:** funcionários do setor de achados e perdidos.

**Objetivo:** cadastrar, procurar por características e controlar devoluções em poucas etapas.

**Escopo:** aplicação desktop local, sem área de estudantes, fotos, internet ou login.
O funcionário continua responsável pela confirmação presencial da propriedade.

## 2. Fluxo e significado das datas — 1 minuto

1. Receber um objeto e cadastrar descrição, categoria e armazenamento.
2. Pesquisar características, com ou sem período de entrada.
3. Abrir detalhes e corrigir informações quando necessário.
4. Conferir a propriedade e registrar devolução, mantendo o histórico.

Exemplo: perda no dia 18, objeto encontrado no dia 21, entrada no setor no dia 23.
A árvore usa **23**, e não 18 ou 21. Período de perda e período de entrada não são equivalentes.
A interface recomenda deixar o período vazio ou ampliá-lo quando houver dúvida.

## 3. Como as estruturas se conectam — 2 minutos

```text
                  23/11/2026
                  /        \
         20/11/2026        25/11/2026

20/11 → [guarda-chuva] → [garrafa vermelha] → fim
23/11 → [garrafa azul] → [chave] → [garrafa azul devolvida] → fim
25/11 → [garrafa plástica azul] → fim
```

- Cada nó da árvore representa uma data, comparada como `date`.
- Menores datas ficam à esquerda; maiores, à direita.
- Uma data repetida aproveita o nó existente e acrescenta um elemento à lista.
- Cada nó da lista guarda objeto e próximo. A lista guarda início e fim.
- O fim permite acrescentar em O(1), depois de localizar a data e verificar o código.
- Não há índice adicional por código, cor ou categoria.

Mostrar `NoData`, `NoObjeto` e `ListaEncadeada.__init__` nos módulos `achados/arvore.py` e `achados/lista.py`.
`NoData.pai` permite subir na própria árvore durante o percurso, sem recursão ou pilha auxiliar.
`ttk.Treeview` é apenas a tabela da interface, sem relação com a implementação acadêmica.

## 4. Operações principais no código — 2 minutos

Abrir os seguintes trechos por seus nomes:

| Arquivo / método | O que explicar |
| --- | --- |
| `achados/lista.py`: `inserir` | Atualização do antigo fim, do novo fim e do início quando vazia |
| `achados/lista.py`: `localizar` | Avança de nó em nó até achar o código ou chegar ao fim |
| `achados/arvore.py`: `inserir` | Decide esquerda/direita; datas iguais usam a mesma lista |
| `achados/arvore.py`: `intervalo` e `_sucessor` | Encontra a primeira data válida e avança em ordem até o limite final |
| `achados/servico.py`: `consultar` | Percorre listas dos nós selecionados e aplica os filtros com E |
| `achados/servico.py`: `devolver` | Atualiza situação e horário, preservando o objeto |

Trecho real de acréscimo na lista:

```python
if self.fim is None:
    self.inicio = novo
else:
    self.fim.proximo = novo
self.fim = novo
```

Trecho real da consulta:

```python
for no in self.arvore.intervalo(inicio, fim):
    for objeto in no.objetos:
```

Sem limites, `intervalo` percorre a árvore inteira em ordem cronológica.
A consulta não abre o JSON e não usa uma coleção nativa como índice.

## 5. Demonstração: garrafa azul sem data de perda — 3 minutos

Preparação: usar uma cópia de trabalho; não apagar dados reais.
Com o aplicativo fechado, importar os exemplos pelo terminal. A importação aceita base existente e não repete o lote.
O roteiro abaixo usa uma base inicialmente vazia para que os códigos sejam 1 a 7.
Em bases com cadastros anteriores, localize os exemplos pela descrição, pois seus códigos serão deslocados.

1. Executar `python3 main.py --importar-demonstracao` e depois `python3 main.py`.
2. Acessar **Consulta e resultados**, escolher **Todos** e pesquisar para mostrar os sete exemplos.
   Selecionar **Disponíveis**. Explicar: “A pessoa procura uma garrafa azul e não sabe quando perdeu”.
3. Informar descrição `garrafa` e cor `AZUL`, sem período. Clicar **Pesquisar**.
4. Mostrar os códigos **1 e 3** disponíveis. Explicar o percurso completo e a busca sem diferenciar caixa.
5. Escolher **Todos** e pesquisar. O código **7**, devolvido, também aparece.
6. Voltar para **Disponíveis**. Abrir **Mais filtros** e preencher entrada de **20/11/2026** até **23/11/2026**.
   Com os filtros de garrafa azul, aparece somente o código **1**. Ambos os limites são inclusivos.
7. Abrir o código 1. Mostrar encontrado em **21/11**, entrada em **23/11** e armazenamento.
8. Corrigir o armazenamento para `Gaveta C2` e salvar. A entrada permanece fixa.
9. Conferir a propriedade presencialmente e registrar a devolução. O objeto deixa a consulta de disponíveis.
10. Consultar **Devolvidos** para demonstrar a preservação do registro e o horário da devolução.
11. Cadastrar um `Estojo verde`, categoria `Material escolar`, armazenamento `B1`, deixando opcionais vazios.
    Explicar código automático e entrada de hoje. Cadastro novo não entra no período histórico, se esse filtro estiver ativo.

A ação de cadastrar limpa os filtros na interface para facilitar localizar o registro novo.
Se houver tempo, fechar e abrir a aplicação para mostrar que os registros persistem, sem duplicar os exemplos.

## 6. Persistência e tratamento de erros — 1 minuto

Mostrar `ArquivoJSON.carregar`, `ArquivoJSON.salvar` e `Sistema.cadastrar`.

- JSON guarda registros, próximo código e marcador de importação; não executa consultas.
- Ao iniciar, cada registro é reinserido na árvore e na lista da data correspondente.
- Códigos duplicados são rejeitados, mesmo em datas diferentes.
- Arquivo ausente inicia uma base vazia; arquivo inválido interrompe a abertura sem sobrescrevê-lo.
- Gravação passa por arquivo temporário. Falha de gravação desfaz a mudança em memória.
- Campo obrigatório vazio, data impossível e período invertido produzem mensagens.
- Código inexistente e devolução repetida são rejeitados nas regras, além dos controles da interface.

## 7. Custos e limitações — 1 minuto e 30 segundos

Use `d` datas, `n` objetos, altura `h`, `k` datas e `m` objetos no período.
Custos considerando textos de tamanho limitado:

| Operação | Custo |
| --- | --- |
| Inserção no fim da lista | O(1) |
| Localização de uma data | O(h) |
| Consulta de intervalo e características | O(h + k + m) |
| Características sem data / localização global por código | O(d + n) |
| Salvar o JSON inteiro | O(d + n) |

**Não afirmar que buscar sempre custa O(log d).** Inserir datas ordenadas pode gerar uma cadeia com `h = d`.
O carregamento de registros salvos cronologicamente também pode degenerar a árvore.
A verificação global de códigos torna a inserção completa linear no pior caso e a reconstrução O(n²).
A gravação completa tem custo próprio, mesmo quando mudar um ponteiro é O(1).

Limitações: base pequena, uma instância por vez, relógio local, entrada fixa, sem exclusão nem auditoria completa.
Melhorias futuras possíveis: aperfeiçoar acessibilidade, validação e estratégia de arquivo/backup.
Balanceamento poderia ser tema de outro trabalho; não foi implementado nesta versão.

## 8. Testes e fechamento — 30 segundos

Executar `python3 -m unittest discover -v`.
Mostrar o resultado real na máquina da apresentação, incluindo qualquer teste ignorado por ausência de display.
Não apresentar tempos ou desempenho como medidos sem realizar uma medição específica.

Os testes abrangem inserção, datas repetidas, intervalo inclusivo, busca sem data, devolução, erros,
JSON, códigos após reinício, falhas de gravação e fluxo gráfico.
O teste de árvore degenerada verifica funcionamento com 1.100 datas; não mede eficiência.
Resultados desta entrega estão em `docs/VERIFICACAO.md`; referências em `docs/FONTES.md`.

## Divisão sugerida para até três integrantes

| Integrante | Partes | Tempo aproximado |
| --- | --- | --- |
| 1 | Problema, fluxo, datas e ligação das estruturas | 4 minutos |
| 2 | Código das operações e persistência/erros | 3 minutos |
| 3 | Demonstração, custos e testes | 6 minutos |

Com dois integrantes, dividir explicação das estruturas/código e demonstração/validação, compartilhando a introdução.
Individualmente, seguir a ordem do roteiro. Cada integrante deve saber explicar todas as etapas.
Revezar o papel de demonstrador durante os ensaios e reservar até cinco minutos para perguntas.

## Perguntas para ensaiar

- **Por que duas estruturas?** A árvore seleciona datas; as listas agrupam e percorrem os objetos dessas datas.
- **Por que não usar a data da perda?** Ela é incerta e pode anteceder o encontro e a entrada no setor.
- **O que acontece com três entradas no mesmo dia?** Um nó de árvore e três nós encadeados nessa lista.
- **Por que buscar sem data é linear?** Não há outro índice; é necessário testar características em todos os objetos.
- **Como evitar código repetido?** Contador persistido, ajuste pelo maior código carregado e verificação nas estruturas.
- **Como repetir a importação?** O comando consulta um marcador persistido e não acrescenta outro lote.
  A primeira importação com cadastros existentes desloca os códigos dos exemplos para preservar os originais.
- **A árvore fica equilibrada?** Não. Datas ordenadas podem gerar uma cadeia.
- **Onde está a pilha de percurso?** Não foi implementada. Sucessores usam filhos e referência ao pai.
- **Por que guardar o pai?** Para subir até o próximo ancestral válido sem recursão.
- **O JSON substitui as estruturas?** Não. Somente carrega e salva; a consulta acontece em memória.
- **Como mudar uma entrada de data?** Esta versão não permite; exigiria reorganizar o registro entre nós.
- **Quem garante que a pessoa é dona?** O funcionário, presencialmente. O sistema somente registra a devolução.
- **Como uma falha de gravação afeta a tela?** O serviço desfaz a alteração; a interface informa o erro.
