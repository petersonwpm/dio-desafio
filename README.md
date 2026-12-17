# Malware simulado com Python

Um exercício simples para observar dois comportamentos: criptografia de arquivos e captura simulada de texto.

A ideia não é criar um malware de verdade, mas entender o que acontece e pensar em como identificar e evitar esse tipo de atividade.

## O que tem aqui

- `src/ransomware_simulator.py`: cria alguns arquivos de teste, criptografa e depois recupera esses arquivos. Também gera uma mensagem de resgate fictícia.
- `src/keylogger_simulator.py`: registra um texto digitado no terminal e permite enviar esse registro para o Mailpit.

O segundo script não captura o teclado do sistema. O texto é informado manualmente durante a simulação. Também não existe execução escondida ou envio para serviços externos.

## Preparando o ambiente

Requisitos: Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

No Windows, a ativação do ambiente virtual é feita com:

```powershell
.venv\Scripts\activate
```

## Simulando o ransomware

Primeiro, crie os arquivos de teste:

```bash
python src/ransomware_simulator.py prepare
```

Depois, execute a criptografia:

```bash
python src/ransomware_simulator.py encrypt
```

Para recuperar os arquivos:

```bash
python src/ransomware_simulator.py recover
```

Os arquivos ficam em `workspace/fixtures/`. O script trabalha somente com esses arquivos criados para o exercício, não recebe caminhos externos e não percorre outros diretórios.

## Simulando o keylogger

Para testar o envio de e-mail, primeiro suba o Mailpit localmente:

```bash
docker run --rm --name appsec-mailpit \
  -p 127.0.0.1:8025:8025 \
  -p 127.0.0.1:1025:1025 \
  axllent/mailpit
```

Registre um texto de exemplo:

```bash
python src/keylogger_simulator.py record
```

Envie o relatório para o Mailpit:

```bash
python src/keylogger_simulator.py send
```

Acesse `http://127.0.0.1:8025` para visualizar a mensagem. O SMTP está fixo em `127.0.0.1:1025`; não há envio para Gmail ou outro servidor externo.

## O que observar

No ransomware, vale observar quais arquivos foram alterados, o que acontece com a chave e como funciona a recuperação.

Na simulação do keylogger, o foco é entender o registro de informações e o envio por SMTP. Aqui usamos texto de exemplo, não eventos reais do teclado.

## Algumas medidas de defesa

- Manter backups e testar a recuperação.
- Usar contas com o mínimo de permissões necessárias.
- Manter sistema e aplicações atualizados.
- Monitorar processos e alterações incomuns em arquivos.
- Observar conexões de saída e envios SMTP inesperados.
- Não guardar senhas diretamente no código.
- Executar experimentos em uma VM isolada, usando dados descartáveis.

## Limites do exercício

Este projeto não implementa ransomware real nem keylogger de sistema. Não há captura global de teclas, persistência, ocultação de processo ou envio externo de dados. Essas limitações são intencionais: o objetivo é estudar os comportamentos e as possibilidades de defesa em um ambiente controlado.
