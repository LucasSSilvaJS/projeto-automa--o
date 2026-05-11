import tkinter as tk # Biblioteca para criar janelas e botões
from tkinter import messagebox, ttk # Alertas e tabelas visuais
import sqlite3 # Banco de dados que não precisa de servidor (salva em arquivo)
from datetime import datetime, timedelta # Para lidar com datas e cálculos de horas

# --- 1. CAMADA DE DADOS (SQLite) ---
def init_db():
    # Conecta ao arquivo (cria se não existir)
    conn = sqlite3.connect("remedios.db")
    cursor = conn.cursor()
    # Cria a tabela para guardar os remédios
    cursor.execute('''CREATE TABLE IF NOT EXISTS lembretes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome TEXT,
                        primeira_dose TEXT,
                        intervalo INTEGER,
                        total_doses INTEGER)''')
    conn.commit()
    conn.close()

# --- 2. CAMADA DE LÓGICA ---
def calcular_proximas_doses(inicio_str, intervalo, qtd):
    formato = "%d/%m/%Y %H:%M" # Define o padrão de data brasileiro
    inicio = datetime.strptime(inicio_str, formato) # Transforma texto em objeto de data
    agenda = []
    
    for i in range(qtd):
        # Soma o intervalo (ex: +8h) multiplicado pelo número da dose
        proxima = inicio + timedelta(hours=i * intervalo)
        agenda.append(proxima.strftime(formato)) # Converte de volta para texto legível
    return agenda

# --- 3. CAMADA DE INTERFACE (GUI) ---
class AppRemedios:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Medicamentos")
        self.root.geometry("600x500")
        
        init_db() # Inicia o banco de dados ao abrir o app
        self.setup_ui() # Desenha os botões e campos
        self.atualizar_lista() # Carrega os dados salvos na tabela

    def setup_ui(self):
        # Frame (caixa) para agrupar o formulário de cadastro
        frame_form = tk.LabelFrame(self.root, text="Novo Lembrete", padx=10, pady=10)
        frame_form.pack(fill="x", padx=10, pady=5)

        # Campos de entrada (Labels e Entrys)
        tk.Label(frame_form, text="Medicamento:").grid(row=0, column=0)
        self.ent_nome = tk.Entry(frame_form)
        self.ent_nome.grid(row=0, column=1)

        tk.Label(frame_form, text="Início (DD/MM/AAAA HH:MM):").grid(row=0, column=2)
        self.ent_inicio = tk.Entry(frame_form)
        # Preenche com a hora atual para facilitar o usuário
        self.ent_inicio.insert(0, datetime.now().strftime("%d/%m/%Y %H:%M"))
        self.ent_inicio.grid(row=0, column=3)

        tk.Label(frame_form, text="Intervalo (Horas):").grid(row=1, column=0)
        self.ent_intervalo = tk.Entry(frame_form)
        self.ent_intervalo.grid(row=1, column=1)

        tk.Label(frame_form, text="Qtd. Doses:").grid(row=1, column=2)
        self.ent_qtd = tk.Entry(frame_form)
        self.ent_qtd.grid(row=1, column=3)

        # Botão para disparar a função de salvar
        btn_salvar = tk.Button(frame_form, text="Salvar", command=self.salvar_remedio, bg="#2ecc71", fg="white")
        btn_salvar.grid(row=2, column=0, columnspan=4, pady=10, sticky="we")

        # Tabela (Treeview) para mostrar os remédios cadastrados
        self.tree = ttk.Treeview(self.root, columns=("ID", "Nome", "Início", "Int.", "Doses"), show="headings")
        self.tree.heading("ID", text="ID"); self.tree.heading("Nome", text="Nome")
        self.tree.heading("Início", text="1ª Dose"); self.tree.heading("Int.", text="Intervalo")
        self.tree.heading("Doses", text="Total")
        self.tree.column("ID", width=30)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Botões de ação (Excluir e Ver Agenda)
        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(pady=10)
        tk.Button(frame_botoes, text="Excluir Selecionado", command=self.excluir_remedio, bg="#e74c3c", fg="white").pack(side="left", padx=5)
        tk.Button(frame_botoes, text="Ver Agenda Completa", command=self.ver_detalhes, bg="#3498db", fg="white").pack(side="left", padx=5)

    def salvar_remedio(self):
        """Pega os dados da tela e salva no banco de dados"""
        try:
            nome = self.ent_nome.get()
            inicio = self.ent_inicio.get()
            intervalo = int(self.ent_intervalo.get())
            qtd = int(self.ent_qtd.get())

            conn = sqlite3.connect("remedios.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO lembretes (nome, primeira_dose, intervalo, total_doses) VALUES (?, ?, ?, ?)",
                           (nome, inicio, intervalo, qtd))
            conn.commit()
            conn.close()
            
            self.atualizar_lista() # Atualiza a tabela visual
            messagebox.showinfo("Sucesso", "Remédio agendado com sucesso!")
        except:
            messagebox.showerror("Erro", "Formato inválido! Verifique os números e a data.")

    def atualizar_lista(self):
        """Limpa a tabela e recarrega os dados do SQLite"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        conn = sqlite3.connect("remedios.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM lembretes")
        for row in cursor.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def excluir_remedio(self):
        """Deleta a linha selecionada na tabela e no banco"""
        item_sel = self.tree.selection()
        if not item_sel:
            return
        # Pega o ID (coluna 0) da linha selecionada
        id_remedio = self.tree.item(item_sel)['values'][0]
        
        conn = sqlite3.connect("remedios.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM lembretes WHERE id=?", (id_remedio,))
        conn.commit()
        conn.close()
        self.atualizar_lista()

    def ver_detalhes(self):
        """Calcula e exibe todas as horas que o remédio deve ser tomado"""
        item_sel = self.tree.selection()
        if not item_sel:
            messagebox.showwarning("Aviso", "Selecione um remédio na lista.")
            return
        
        dados = self.tree.item(item_sel)['values']
        # Chama a função de lógica para calcular as datas
        agenda = calcular_proximas_doses(dados[2], dados[3], dados[4])
        lista_formatada = "\n".join(agenda)
        messagebox.showinfo(f"Agenda: {dados[1]}", f"Você deve tomar em:\n\n{lista_formatada}")

# --- INICIALIZAÇÃO ---
if __name__ == "__main__":
    root = tk.Tk()
    app = AppRemedios(root)
    root.mainloop() # Mantém a janela aberta