# 💊 Gestor de Medicamentos

Aplicação Windows para automação de horários de remédios.

## Como usar:
1. Digite o nome do medicamento.
2. Informe a data e hora que tomou a **primeira vez**.
3. Defina de quantas em quantas horas deve tomar.
4. Defina o total de doses (ex: se for por 7 dias, 3x ao dia = 21 doses).
5. Clique em 'Salvar'.
6. Selecione o item na lista e clique em 'Ver Agenda Completa' para ver todos os horários futuros.

## Técnico:
- Criado em Python (Tkinter + SQLite3).
- O executável fica na pasta `dist/` após o comando PyInstaller.
- O banco de dados `remedios.db` é criado automaticamente.

### Resumo dos comandos para criar o executável:

1.  **Criação:** `python -m venv .venv`
2.  **Ativação:** `.\.venv\Scripts\Activate.ps1`
3.  **Instalação:** `pip install pyinstaller`
4.  **Compilação:** `pyinstaller --noconsole --onefile main.py`