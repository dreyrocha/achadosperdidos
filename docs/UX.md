# Reorganização de UX

Objetivo: facilitar cadastro e consulta com menos informação simultânea, preservando a aparência
nativa, simples e funcional do Tkinter. Não foram adicionados cores próprias, sombras ou efeitos.

## Decisões aplicadas

| Problema observado na interface anterior | Mudança | Motivo |
| --- | --- | --- |
| A consulta abria antes do cadastro | Cadastro é a primeira aba e a tela inicial | Atender à ordem de trabalho solicitada |
| Sete campos apareciam com o mesmo peso | Três obrigatórios primeiro; informações opcionais expansíveis | Concentrar atenção no necessário para registrar |
| Muitos filtros ocupavam a tela antes dos resultados | Descrição, cor e situação visíveis; categoria, local e período em Mais filtros | Mostrar primeiro os critérios do exemplo de uso e reservar espaço para resultados |
| Importação de exemplos ocupava a interface cotidiana | Comando de terminal documentado, sem botão ou aviso | Manter o foco nas tarefas do funcionário |
| Exemplos devolvidos não apareciam na consulta padrão | Instrução no terminal para consultar Todos | Manter disponíveis como padrão cotidiano e explicar como ver o histórico |
| Tela vazia não indicava o próximo passo | Mensagem distingue base vazia de busca sem correspondência | Orientar cadastro ou revisão dos filtros |
| Sucessos exigiam fechar caixas de mensagem | Confirmações no rodapé | Reduzir interrupções nas tarefas rotineiras |
| Detalhes podia abrir vazio | Aba desabilitada até abrir um resultado; botão habilitado com seleção | Evitar ações sem contexto |
| Filtros recolhidos poderiam ser esquecidos | Resumo textual dos critérios da última consulta sempre visível | Tornar as restrições reconhecíveis |
| Opção secundária poderia apagar a entrada ao recolher | Valores são preservados ao recolher campos ou filtros | Evitar retrabalho |

O formulário mantém os rótulos visíveis. A edição mostra os opcionais abertos para conferir todos os dados.
A consulta aceita Enter nos filtros e duplo clique/Enter na linha selecionada.
O rodapé informa sucesso; erros continuam com mensagens explícitas, e a devolução exige confirmação presencial.
A importação pelo terminal acrescenta exemplos sem substituir os cadastros existentes.
A tela não exibe instruções de importação nem aviso permanente de salvamento automático.

## Fundamentação

As [heurísticas de Nielsen](https://www.nngroup.com/articles/ten-usability-heuristics/)
orientam visibilidade de estado, reconhecimento e simplicidade.
A [divulgação progressiva](https://www.nngroup.com/articles/progressive-disclosure/)
fundamenta mostrar opções secundárias sob demanda.
As orientações de [formulários](https://design-system.service.gov.uk/patterns/question-pages/)
e [botões](https://design-system.service.gov.uk/components/button/) do GOV.UK ajudam
na identificação de opcionais e na clareza das ações.

A decisão de iniciar em Cadastro e conservar a aparência nativa atende à preferência do solicitante;
não é apresentada como regra universal de UX. Os filtros principais seguem o cenário acadêmico da garrafa azul,
sem afirmar que sejam os mais frequentes entre funcionários reais.

## Verificação e limites

Testes do terminal verificam a importação dos exemplos; testes gráficos verificam a aba inicial e o fluxo de cadastro/edição/devolução,
a preservação dos opcionais e o resumo de filtros mesmo recolhidos.
O encaixe das áreas é verificado na sessão gráfica, com campos compactos e expandidos.

Não houve pesquisa com funcionários, medição de tempo de tarefa ou teste de acessibilidade com leitores de tela.
As mudanças procuram reduzir esforço cognitivo com base em princípios; a redução real ainda precisa ser validada.
Uma avaliação futura simples pode pedir a um colega: cadastrar um objeto, localizar garrafa azul sem data
e consultar uma devolução, observando dúvidas, erros e necessidade de ajuda.
