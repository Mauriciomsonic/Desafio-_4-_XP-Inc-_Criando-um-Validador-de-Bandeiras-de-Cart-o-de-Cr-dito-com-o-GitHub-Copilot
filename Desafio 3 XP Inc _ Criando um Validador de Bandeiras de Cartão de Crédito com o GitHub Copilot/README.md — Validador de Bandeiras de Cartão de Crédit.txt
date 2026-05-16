# Validador de Bandeiras de Cartão de Crédito

## Introdução

Este projeto implementa um **validador automatizado de bandeiras de cartão de crédito** em Python, com foco em análise de número de cartão, identificação da bandeira e validação estrutural do valor informado.

A solução foi estruturada para ser **simples de manter, extensível e confiável**, utilizando boas práticas de programação, tratamento de exceções e validações consistentes. O objetivo é permitir que qualquer usuário com conhecimento intermediário ou avançado consiga compreender, executar e adaptar o procedimento com facilidade.

---

## Objetivos

- Validar a estrutura básica de um número de cartão de crédito.
- Identificar a bandeira com base em prefixos e padrões conhecidos.
- Aplicar validação algorítmica do número utilizando o **algoritmo de Luhn**.
- Retornar um resultado padronizado informando:
  - validade do cartão;
  - bandeira identificada;
  - possíveis erros de entrada;
  - observações técnicas para depuração.
- Servir como base para integração em sistemas de cadastro, checkout, antifraude e validação de dados.

---

## Escopo do Procedimento

O procedimento descrito neste documento cobre:

1. Entrada de um número de cartão.
2. Normalização da entrada.
3. Verificação do formato.
4. Identificação da bandeira.
5. Validação do dígito verificador com Luhn.
6. Geração do resultado final.
7. Registro de erros e tratamento de exceções.

---

## Pré-requisitos

### Requisitos de ambiente

- Python 3.10 ou superior
- Sistema operacional Linux, Windows ou macOS
- Permissão para execução de scripts Python
- Editor de código ou IDE de sua preferência

### Dependências

Este procedimento pode ser executado sem bibliotecas externas, utilizando apenas a biblioteca padrão do Python.

### Arquivos esperados

- Arquivo principal Python, por exemplo:
  ```text
  credit_card_validator.py
