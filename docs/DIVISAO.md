# Divisão do projeto entre os três estudantes

Cada integrante aprofunda uma parte e apresenta seu funcionamento. Todos devem compreender o fluxo completo:
**interface → regras → árvore e listas → arquivo JSON**.

## Estudante 1 — Estruturas de dados

**Arquivos:** `achados/lista.py`, `achados/arvore.py` e `tests/test_estruturas.py`.

- Nós, referências de início/fim e encadeamento dos objetos.
- Inserção e agrupamento dos objetos na mesma data.
- Busca por data, intervalo inclusivo e percurso cronológico.
- Custos das operações e pior caso da árvore sem balanceamento.

**Apresentação:** desenhar uma árvore com três datas e suas listas; mostrar as operações no código. **Tempo: 4 minutos.**

## Estudante 2 — Modelo, regras e persistência

**Arquivos:** `achados/modelo.py`, `achados/servico.py`, `achados/persistencia.py` e `tests/test_sistema.py`.

- Campos obrigatórios e opcionais; diferença entre perda, encontro e entrada.
- Geração de códigos, filtros combinados, edição e devolução.
- Gravação do JSON e reconstrução das estruturas ao iniciar.
- Validações, duplicatas e tratamento de falhas de leitura/gravação.

**Apresentação:** acompanhar um objeto do cadastro à devolução e explicar como fica salvo. **Tempo: 4 minutos.**

## Estudante 3 — Interface, terminal e demonstração

**Arquivos:** `achados/interface.py`, `main.py`, `tests/test_interface.py` e `tests/test_terminal.py`.

- Problema da agenda física, público e objetivo do sistema.
- Três áreas da interface e chamadas às regras do sistema.
- Comandos `python3 main.py abrir`, `demo` e `limpar`.
- Demonstração da busca de uma garrafa azul sem data, correção e devolução.

**Apresentação:** introduzir o problema em **1 minuto**; ao final, demonstrar a aplicação e os testes em **4 minutos**.

## Sequência e preparação

**Ordem:** introdução do estudante 3 → estudante 1 → estudante 2 → demonstração do estudante 3.
**Duração total:** aproximadamente 13 minutos, seguida das perguntas.

Todos devem saber explicar que a árvore usa a entrada no setor, que o JSON não executa consultas e que a busca sem data percorre todos os objetos. Cada estudante apresenta os testes da sua parte.
