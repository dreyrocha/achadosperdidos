# Verificação da entrega

Ambiente observado: Python 3.12.3 e Tkinter 8.6, Linux.

## Testes executados

Comando, executado com acesso à sessão gráfica:

```bash
python3 -m unittest discover -v
```

Resultado observado: **34 testes executados, todos aprovados, sem testes ignorados**.

- 8 testes de árvore/lista, incluindo 1.100 datas em ordem e limites inclusivos.
- 19 testes das regras/persistência, incluindo códigos após reinício e falhas de leitura/gravação.
- 3 testes integrados com Tk real: demonstração, busca de garrafa azul sem data, data inválida,
  seleção, correção, devolução, novo cadastro e leitura do arquivo salvo;
  aba Cadastro inicial, filtros recolhidos com resumo explícito e preservação de campos opcionais.
- 4 testes de terminal, incluindo importação sem Tkinter/display, repetição, base existente e falhas.

No teste gráfico, caixas de mensagem são simuladas para evitar interação manual;
a janela, os campos, o Treeview, o serviço e o arquivo JSON são reais.
Os arquivos de teste ficam em diretórios temporários. A base `dados/registros.json` não foi criada por esses testes.

Uma execução anterior dentro da sessão restrita aprovou os 24 testes de regras/estruturas e ignorou
os testes gráficos, por não conseguir conectar ao display. A execução final com acesso ao display
verificou os testes descritos acima, incluindo a importação pelo terminal e os três testes gráficos.

## Outras verificações

- `python3 -m compileall -q achados main.py`: concluído sem erros de sintaxe na implementação.
- Janela construída em 1100 × 780 e 920 × 700: verificação programática das três áreas
  não encontrou componentes mapeados fora dos limites da janela. A conferência da reorganização
  incluiu base vazia/com exemplos e campos compactos/expandidos, preservando o tema nativo.
- A tentativa de captura de tela pelo ambiente falhou; não há captura ou aprovação visual baseada nela.
  A verificação gráfica desta entrega se limita ao fluxo integrado e às dimensões dos componentes.

Não foram realizados benchmarks, ensaios de múltiplas instâncias, testes de falta de energia
ou verificação em Windows/macOS. Os números de testes acima são resultados reais, não estimativas.
Execute novamente a suíte e ensaie a interface no computador da apresentação.
