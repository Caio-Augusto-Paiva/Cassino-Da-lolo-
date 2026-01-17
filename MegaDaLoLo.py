import tkinter as tk
from tkinter import messagebox
import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime
import random

# --- Configuração do Banco de Dados ---


def init_db():
    conn = sqlite3.connect("ranking_numeros.db")
    cursor = conn.cursor()
    # Criamos uma tabela simples com uma coluna para o número e data
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            valor TEXT NOT NULL,
            data TEXT
        )
    """)

    # Verifica se a coluna 'data' existe (migração automática para bancos antigos)
    cursor.execute("PRAGMA table_info(registros)")
    colunas = [c[1] for c in cursor.fetchall()]
    if 'data' not in colunas:
        cursor.execute("ALTER TABLE registros ADD COLUMN data TEXT")

    conn.commit()
    conn.close()


def salvar_no_sqlite():
    try:
        # 1. Validação da Data
        data_str = entry_data.get().strip()
        if not data_str:
            raise ValueError(
                "ERRO: A data do jogo é obrigatória! Preencha o campo de data.")

        # Opcional: Validar formato da data
        try:
            datetime.strptime(data_str, "%d/%m/%Y")
        except ValueError:
            raise ValueError("Data inválida. Use o formato DD/MM/AAAA.")

        # 2. Validação dos Números (Todos devem estar preenchidos)
        numeros = [entry.get().strip() for entry in entries]

        # Verifica se algum campo está vazio
        if any(not n for n in numeros):
            raise ValueError("ERRO: Todos os 6 números devem ser preenchidos!")

        # Validação: Garante que são inteiros e dentro do intervalo (1-60)
        validados = []
        for n in numeros:
            try:
                v = int(n)
            except ValueError:
                raise ValueError(f"O valor '{n}' não é um número válido.")

            if v < 1 or v > 60:
                raise ValueError(
                    f"O número {v} é inválido. Digite apenas entre 01 e 60.")

            # Formata para dois dígitos (ex: 1 -> "01", 53 -> "53")
            validados.append(f"{v:02d}")

        conn = sqlite3.connect("ranking_numeros.db")
        cursor = conn.cursor()

        # Inserção em massa (mais eficiente)
        cursor.executemany("INSERT INTO registros (valor, data) VALUES (?, ?)", [
                           (n, data_str) for n in validados])

        conn.commit()
        conn.close()

        messagebox.showinfo("Sucesso", "6 números e data salvos no SQLite!")
        for entry in entries:
            entry.delete(0, tk.END)

    except ValueError as ve:
        messagebox.showerror("Erro", str(ve))
    except Exception as e:
        messagebox.showerror("Erro", f"Falha no banco: {e}")


def gerar_ranking_sql():
    try:
        conn = sqlite3.connect("ranking_numeros.db")
        cursor = conn.cursor()

        # O SQL já faz o trabalho de contagem e ordenação
        query = """
            SELECT valor, COUNT(valor) as frequencia 
            FROM registros 
            GROUP BY valor 
            ORDER BY frequencia DESC 
            LIMIT 10
        """
        cursor.execute(query)
        dados = cursor.fetchall()
        conn.close()

        if not dados:
            messagebox.showwarning("Aviso", "Banco de dados vazio.")
            return

        labels = [str(d[0]) for d in dados]
        valores = [d[1] for d in dados]

        # Configura o gráfico e habilita interatividade
        fig, ax = plt.subplots(figsize=(9, 5))
        bars = ax.bar(labels, valores, color='#2c3e50')

        ax.set_xlabel('Número')
        ax.set_ylabel('Vezes que apareceu')
        ax.set_title('Top 10 (Clique na barra para ver as datas)')
        ax.grid(axis='y', linestyle='--', alpha=0.7)

        # Habilita o picker (área clicável) em cada barra
        for bar in bars:
            bar.set_picker(True)

        def on_pick(event):
            if event.artist in bars:
                # Descobre qual barra foi clicada
                idx = list(bars).index(event.artist)
                numero = labels[idx]

                # Busca datas no banco
                try:
                    conn2 = sqlite3.connect("ranking_numeros.db")
                    c2 = conn2.cursor()
                    c2.execute(
                        "SELECT data FROM registros WHERE valor = ? ORDER BY id DESC", (numero,))
                    res = c2.fetchall()
                    conn2.close()

                    datas = [r[0] for r in res if r[0]]

                    if datas:
                        msg = "\n".join(datas[:20])  # Mostra as 20 últimas
                        if len(datas) > 20:
                            msg += f"\n...e mais {len(datas)-20} datas."
                        texto = f"Datas sorteadas para o número {numero}:\n\n{msg}"
                    else:
                        texto = f"O número {numero} não tem datas registradas (antigo)."

                    messagebox.showinfo(f"Histórico: {numero}", texto)

                except Exception as err:
                    print(f"Erro no click: {err}")

        fig.canvas.mpl_connect('pick_event', on_pick)
        plt.show()

    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao processar SQL: {e}")


def gerar_aleatorio_individual(entry):
    """Gera um número aleatório entre 1 e 60 para um campo específico"""
    num = random.randint(1, 60)
    entry.delete(0, tk.END)
    entry.insert(0, f"{num:02d}")


def gerar_jogo_completo():
    """Gera 6 números únicos aleatórios e preenche os campos"""
    nums = sorted(random.sample(range(1, 61), 6))
    for entry, num in zip(entries, nums):
        entry.delete(0, tk.END)
        entry.insert(0, f"{num:02d}")


# --- Interface Gráfica ---
init_db()
root = tk.Tk()
root.title("Engenharia de Dados - SQLite")
root.geometry("350x550")

tk.Label(root, text="Entrada de Dados (SQLite)",
         font=("Arial", 12, "bold")).pack(pady=10)

tk.Label(root, text="Data do Jogo (DD/MM/AAAA):",
         font=("Arial", 10)).pack(pady=2)
entry_data = tk.Entry(root, justify='center', font=("Arial", 10))
entry_data.pack(pady=5)
entry_data.insert(0, datetime.now().strftime("%d/%m/%Y"))

# Botão para gerar todos os números
tk.Button(root, text="Gerar Jogo Completo (Surpresinha)", command=gerar_jogo_completo,
          bg="#8e44ad", fg="white", width=30).pack(pady=10)

entries = []
for i in range(6):
    frame = tk.Frame(root)
    frame.pack(pady=3)

    en = tk.Entry(frame, justify='center', font=("Arial", 10), width=10)
    en.pack(side=tk.LEFT)
    entries.append(en)

    # Botão para gerar número individual
    # O lambda captura o 'en' atual como valor padrão
    tk.Button(frame, text="🎲", command=lambda e=en: gerar_aleatorio_individual(e),
              font=("Arial", 8), bg="#f1c40f").pack(side=tk.LEFT, padx=5)

tk.Button(root, text="Salvar no Banco", command=salvar_no_sqlite,
          bg="#27ae60", fg="white", width=20).pack(pady=20)
tk.Button(root, text="Gerar Ranking", command=gerar_ranking_sql,
          bg="#2980b9", fg="white", width=20).pack(pady=5)

root.mainloop()
