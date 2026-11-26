# Fontes e bibliotecas

Referências efetivamente abertas durante o desenvolvimento. Não foram usadas bibliotecas externas para implementar as estruturas.
A documentação online foi consultada durante a produção; não é necessária para executar o programa.

| Fonte oficial | Uso no projeto |
| --- | --- |
| [Python — tkinter](https://docs.python.org/3/library/tkinter.html) | Janela, variáveis, eventos, caixas de mensagem e diagnóstico com `python -m tkinter` |
| [Python — tkinter.ttk](https://docs.python.org/3/library/tkinter.ttk.html) | Notebook, formulários, botões, Treeview e barras de rolagem |
| [Python — json](https://docs.python.org/3/library/json.html) | Serialização e leitura do arquivo local |
| [Python — datetime](https://docs.python.org/3/library/datetime.html) | Datas reais, relógio local, ISO 8601 e formatação brasileira |
| [Python — pathlib](https://docs.python.org/3/library/pathlib.html) | Caminhos, leitura, escrita e substituição de arquivos |
| [Python — dataclasses](https://docs.python.org/3/library/dataclasses.html) | Modelo, nó de lista e cópia validada para edição |
| [Python — unittest](https://docs.python.org/3/library/unittest.html) | TestCase, descoberta, asserções, isolamento e testes essenciais |
| [Ubuntu — pacote python3-tk](https://packages.ubuntu.com/noble/python3-tk) | Identificação do pacote de suporte a Tkinter no Ubuntu 24.04 |

Outros módulos da biblioteca padrão utilizados: `sys` para saída e diagnóstico de inicialização;
`tempfile` para isolamento de testes; `unittest.mock` para falhas de disco, relógio/controladores e caixas de mensagem.
Não há dependências de terceiros em produção ou nos testes.

A árvore e a lista foram implementadas neste projeto a partir dos requisitos fornecidos na atividade.
Não foram copiadas de uma biblioteca de estruturas. As análises de custo são deduções do código,
não resultados de benchmarks nem citações atribuídas a autores não consultados.

Assistência de desenvolvimento: código, testes e material inicial produzidos com apoio de OpenAI Codex,
a partir dos requisitos do solicitante. O grupo deve revisar, executar, adaptar às regras da disciplina
e compreender integralmente o conteúdo antes de apresentá-lo.
