import tkinter as tk
from tkinter import ttk, messagebox
import requests


BASE_URL = "http://localhost:5000/oficina"


class OficinaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gerenciamento de Oficina Mecânica")
        self.root.minsize(1100, 650)
        
        self.setup_theme()
        self.setup_notebook()
        
        self.aba_cliente = AbaCliente(self.notebook)
        self.aba_funcionario = AbaFuncionario(self.notebook)
        self.aba_veiculo = AbaVeiculo(self.notebook)
        self.aba_ordem = AbaOrdemServico(self.notebook, self.aba_cliente, self.aba_veiculo, self.aba_funcionario)
        
        self.notebook.add(self.aba_cliente.frame, text="Clientes")
        self.notebook.add(self.aba_funcionario.frame, text="Funcionários")
        self.notebook.add(self.aba_veiculo.frame, text="Veículos")
        self.notebook.add(self.aba_ordem.frame, text="Ordens de Serviço")
        
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
    
    def setup_theme(self):
        style = ttk.Style()
        style.theme_use("default")  # Tenta usar o tema padrão
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("TLabelFrame.Label", font=("Segoe UI", 11, "bold"))
        # Estilo para a Treeview
        style.configure("Treeview", font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        # Garantir que a seleção fique destacada
        style.map("Treeview",
          background=[("selected", "#0078D7"), ("!selected", "white")],
          foreground=[("selected", "white"), ("!selected", "black")],
          fieldbackground=[("!selected", "white")])
    
    def setup_notebook(self):
        self.notebook = ttk.Notebook(self.root)
    
    def on_tab_changed(self, event):
        selected_tab = event.widget.select()
        tab_text = event.widget.tab(selected_tab, "text")
        
        if tab_text == "Clientes":
            self.aba_cliente.carregar_dados()
        elif tab_text == "Funcionários":
            self.aba_funcionario.carregar_dados()
        elif tab_text == "Veículos":
            self.aba_veiculo.carregar_clientes()
            self.aba_veiculo.carregar_dados()
        elif tab_text == "Ordens de Serviço":
            self.aba_ordem.carregar_dados_combos()
            self.aba_ordem.carregar_dados()


class AbaBase:
    def __init__(self, parent, endpoint):
        self.parent = parent
        self.endpoint = endpoint
        self.frame = ttk.Frame(parent)
        self.dados = []
        self.item_selecionado = None
        
        self.setup_layout()
        self.carregar_dados()
    
    def setup_layout(self):
        pass
    
    def carregar_dados(self):
        try:
            response = requests.get(f"{BASE_URL}/{self.endpoint}", timeout=5)
            response.raise_for_status()
            self.dados = response.json()
            self.atualizar_tabela()
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Erro de Conexão", "Servidor Flask indisponível!\nVerifique se está rodando em http://localhost:5000")
        except requests.exceptions.Timeout:
            messagebox.showerror("Erro de Timeout", "Tempo de conexão esgotado!")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao carregar dados:\n{str(e)}")
    
    def atualizar_tabela(self):
        print(f"[DEBUG] atualizar_tabela - dados carregados: {self.dados}")
        for item in self.tabela.get_children():
            self.tabela.delete(item)
        
        for dado in self.dados:
            valores = self.get_valores_tabela(dado)
            print(f"[DEBUG] Inserindo na tabela: {valores}")
            self.tabela.insert("", tk.END, values=valores)
    
    def get_valores_tabela(self, dado):
        return []
    
    def on_select_tabela(self, event):
        print("\n[DEBUG] === on_select_tabela disparado! ===")
        print(f"[DEBUG] Evento: {event}")
        selected = self.tabela.selection()
        print(f"[DEBUG] Itens selecionados: {selected}")
        if selected:
            self.item_selecionado = selected[0]
            item = self.tabela.item(self.item_selecionado)
            print(f"[DEBUG] Dados do item: {item}")
            print(f"[DEBUG] Valores do item: {item['values']}")
            self.preencher_formulario(item["values"])
            print(f"[DEBUG] item_selecionado definido como: {self.item_selecionado}")
        else:
            print("[DEBUG] Nenhum item selecionado!")
            self.item_selecionado = None
        print("[DEBUG] === Fim on_select_tabela ===\n")
    
    def preencher_formulario(self, valores):
        pass
    
    def limpar_formulario(self):
        print("\n[DEBUG] === limpar_formulario chamado! ===")
        print(f"[DEBUG] item_selecionado ANTES: {self.item_selecionado}")
        pass
    
    def validar_dados(self):
        return True
    
    def get_dados_formulario(self):
        return {}
    
    def cadastrar(self):
        if not self.validar_dados():
            return
        
        dados = self.get_dados_formulario()
        try:
            # Não envia o ID quando está cadastrando novo item
            if dados.get("id") is None:
                del dados["id"]
            
            response = requests.post(f"{BASE_URL}/{self.endpoint}", json=dados, timeout=5)
            if response.status_code in (400, 409):
                try:
                    erro_info = response.json()
                    mensagem = erro_info.get("mensagem", erro_info.get("erro", erro_info.get("message", str(erro_info))))
                except:
                    mensagem = response.text or "Erro de validação!"
                messagebox.showwarning("Aviso", f"Erro da API:\n{mensagem}")
                return
            response.raise_for_status()
            messagebox.showinfo("Sucesso", "Cadastro realizado com sucesso!")
            self.limpar_formulario()
            self.carregar_dados()
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Erro de Conexão", "Servidor Flask indisponível!\nVerifique se está rodando em http://localhost:5000")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro:\n{str(e)}")
    
    def editar(self):
        print(f"[DEBUG] editar() chamado! item_selecionado: {self.item_selecionado}")
        if not self.item_selecionado:
            messagebox.showwarning("Aviso", "Selecione um item na tabela!")
            return
        if not self.validar_dados():
            return
        
        dados = self.get_dados_formulario()
        item_id = dados.get("id")
        print(f"[DEBUG] editar() - dados do formulario: {dados}, item_id: {item_id}")
        if item_id is None:
            messagebox.showwarning("Aviso", "ID é obrigatório para editar!")
            return
        try:
            response = requests.put(f"{BASE_URL}/{self.endpoint}/{item_id}", json=dados, timeout=5)
            if response.status_code in (400, 409):
                try:
                    erro_info = response.json()
                    mensagem = erro_info.get("mensagem", erro_info.get("erro", erro_info.get("message", str(erro_info))))
                except:
                    mensagem = response.text or "Erro de validação!"
                messagebox.showwarning("Aviso", f"Erro da API:\n{mensagem}")
                return
            response.raise_for_status()
            messagebox.showinfo("Sucesso", "Edição realizada com sucesso!")
            self.limpar_formulario()
            self.carregar_dados()
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Erro de Conexão", "Servidor Flask indisponível!\nVerifique se está rodando em http://localhost:5000")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro:\n{str(e)}")
    
    def excluir(self):
        if not self.item_selecionado:
            messagebox.showwarning("Aviso", "Selecione um item na tabela!")
            return
        
        if not messagebox.askyesno("Confirmação", "Tem certeza que deseja excluir este item?"):
            return
        
        item = self.tabela.item(self.item_selecionado)
        item_id = item["values"][0]
        try:
            response = requests.delete(f"{BASE_URL}/{self.endpoint}/{item_id}", timeout=5)
            if response.status_code in (400, 404, 409):
                try:
                    erro_info = response.json()
                    mensagem = erro_info.get("mensagem", erro_info.get("erro", erro_info.get("message", str(erro_info))))
                except:
                    mensagem = response.text or "Erro ao excluir!"
                messagebox.showwarning("Aviso", f"Erro da API:\n{mensagem}")
                return
            response.raise_for_status()
            messagebox.showinfo("Sucesso", "Exclusão realizada com sucesso!")
            self.limpar_formulario()
            self.carregar_dados()
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Erro de Conexão", "Servidor Flask indisponível!\nVerifique se está rodando em http://localhost:5000")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro:\n{str(e)}")


class AbaCliente(AbaBase):
    def __init__(self, parent):
        super().__init__(parent, "clientes")
    
    def setup_layout(self):
        left_frame = ttk.LabelFrame(self.frame, text="Dados do Cliente", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_id = ttk.Entry(left_frame, width=30)
        self.entry_id.grid(row=0, column=1, pady=5)
        
        ttk.Label(left_frame, text="Nome:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(left_frame, width=30)
        self.entry_nome.grid(row=1, column=1, pady=5)
        
        ttk.Label(left_frame, text="CPF:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_cpf = ttk.Entry(left_frame, width=30)
        self.entry_cpf.grid(row=2, column=1, pady=5)
        
        ttk.Label(left_frame, text="Idade:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_idade = ttk.Entry(left_frame, width=30)
        self.entry_idade.grid(row=3, column=1, pady=5)
        
        ttk.Label(left_frame, text="Telefone:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.entry_telefone = ttk.Entry(left_frame, width=30)
        self.entry_telefone.grid(row=4, column=1, pady=5)
        
        ttk.Label(left_frame, text="Endereço:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.entry_endereco = ttk.Entry(left_frame, width=30)
        self.entry_endereco.grid(row=5, column=1, pady=5)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_frame, text="➕ Cadastrar", command=self.cadastrar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Editar", command=self.editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Excluir", command=self.excluir).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Limpar", command=self.limpar_formulario).pack(side=tk.LEFT, padx=5)
        
        right_frame = ttk.LabelFrame(self.frame, text="Listagem de Clientes", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.tabela = ttk.Treeview(right_frame, columns=("id", "nome", "cpf", "idade", "telefone", "endereco"), show="headings", selectmode="browse")
        self.tabela.heading("id", text="ID")
        self.tabela.heading("nome", text="Nome")
        self.tabela.heading("cpf", text="CPF")
        self.tabela.heading("idade", text="Idade")
        self.tabela.heading("telefone", text="Telefone")
        self.tabela.heading("endereco", text="Endereço")
        
        self.tabela.column("id", width=50)
        self.tabela.column("nome", width=200)
        self.tabela.column("cpf", width=120)
        self.tabela.column("idade", width=50)
        self.tabela.column("telefone", width=120)
        self.tabela.column("endereco", width=200)
        
        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tabela.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.tabela.xview)
        self.tabela.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tabela.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar_y.grid(row=0, column=1, sticky=tk.NS)
        scrollbar_x.grid(row=1, column=0, sticky=tk.EW)
        
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        
        self.tabela.bind("<<TreeviewSelect>>", self.on_select_tabela)
    
    def get_valores_tabela(self, dado):
        return (
            dado.get("id"),
            dado.get("nome"),
            dado.get("cpf") or "",
            dado.get("idade") or "",
            dado.get("telefone") or "",
            dado.get("endereco") or ""
        )
    
    def preencher_formulario(self, valores):
        print("\n[DEBUG] === AbaCliente.preencher_formulario chamado! ===")
        print(f"[DEBUG] Valores recebidos: {valores}")
        print(f"[DEBUG] item_selecionado ANTES de limpar campos: {self.item_selecionado}")
        # Limpar apenas os campos do formulário, SEM alterar item_selecionado ou seleção da tabela
        self.entry_id.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.entry_cpf.delete(0, tk.END)
        self.entry_idade.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.entry_endereco.delete(0, tk.END)
        # Agora preencher os campos
        self.entry_id.insert(0, valores[0])
        self.entry_nome.insert(0, valores[1])
        self.entry_cpf.insert(0, valores[2] if valores[2] is not None else "")
        self.entry_idade.insert(0, valores[3] if valores[3] is not None else "")
        self.entry_telefone.insert(0, valores[4] if valores[4] is not None else "")
        self.entry_endereco.insert(0, valores[5] if valores[5] is not None else "")
        print(f"[DEBUG] item_selecionado DEPOIS de preencher formulário: {self.item_selecionado}")
        print("[DEBUG] === Fim AbaCliente.preencher_formulario ===\n")
    
    def limpar_formulario(self):
        print("\n[DEBUG] === AbaCliente.limpar_formulario chamado! ===")
        print(f"[DEBUG] item_selecionado ANTES: {self.item_selecionado}")
        self.entry_id.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.entry_cpf.delete(0, tk.END)
        self.entry_idade.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.entry_endereco.delete(0, tk.END)
        self.item_selecionado = None
        for item in self.tabela.selection():
            self.tabela.selection_remove(item)
        print(f"[DEBUG] item_selecionado DEPOIS: {self.item_selecionado}")
        print("[DEBUG] === Fim AbaCliente.limpar_formulario ===\n")
    
    def validar_dados(self):
        if not self.entry_nome.get().strip():
            messagebox.showwarning("Aviso", "Nome é obrigatório!")
            return False
        if not self.entry_cpf.get().strip():
            messagebox.showwarning("Aviso", "CPF é obrigatório!")
            return False
        return True
    
    def get_dados_formulario(self):
        dados = {
            "nome": self.entry_nome.get().strip(),
            "cpf": self.entry_cpf.get().strip(),
            "telefone": self.entry_telefone.get().strip(),
            "endereco": self.entry_endereco.get().strip()
        }
        # Adiciona a idade apenas se o campo não estiver vazio
        idade_valor = self.entry_idade.get().strip()
        if idade_valor:
            dados["idade"] = int(idade_valor)
        # Apenas adiciona o ID se ele tiver valor
        id_valor = self.entry_id.get().strip()
        if id_valor:
            dados["id"] = int(id_valor)
        return dados


class AbaFuncionario(AbaBase):
    def __init__(self, parent):
        super().__init__(parent, "funcionarios")
    
    def setup_layout(self):
        left_frame = ttk.LabelFrame(self.frame, text="Dados do Funcionário", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_id = ttk.Entry(left_frame, width=30)
        self.entry_id.grid(row=0, column=1, pady=5)
        
        ttk.Label(left_frame, text="Nome:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(left_frame, width=30)
        self.entry_nome.grid(row=1, column=1, pady=5)
        
        ttk.Label(left_frame, text="CPF:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_cpf = ttk.Entry(left_frame, width=30)
        self.entry_cpf.grid(row=2, column=1, pady=5)
        
        ttk.Label(left_frame, text="Idade:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_idade = ttk.Entry(left_frame, width=30)
        self.entry_idade.grid(row=3, column=1, pady=5)
        
        ttk.Label(left_frame, text="Cargo:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.entry_cargo = ttk.Entry(left_frame, width=30)
        self.entry_cargo.grid(row=4, column=1, pady=5)
        
        ttk.Label(left_frame, text="Salário:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.entry_salario = ttk.Entry(left_frame, width=30)
        self.entry_salario.grid(row=5, column=1, pady=5)
        
        ttk.Label(left_frame, text="Telefone:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.entry_telefone = ttk.Entry(left_frame, width=30)
        self.entry_telefone.grid(row=6, column=1, pady=5)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_frame, text="➕ Cadastrar", command=self.cadastrar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Editar", command=self.editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Excluir", command=self.excluir).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Limpar", command=self.limpar_formulario).pack(side=tk.LEFT, padx=5)
        
        right_frame = ttk.LabelFrame(self.frame, text="Listagem de Funcionários", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.tabela = ttk.Treeview(right_frame, columns=("id", "nome", "cpf", "idade", "cargo", "salario", "telefone"), show="headings", selectmode="browse")
        self.tabela.heading("id", text="ID")
        self.tabela.heading("nome", text="Nome")
        self.tabela.heading("cpf", text="CPF")
        self.tabela.heading("idade", text="Idade")
        self.tabela.heading("cargo", text="Cargo")
        self.tabela.heading("salario", text="Salário")
        self.tabela.heading("telefone", text="Telefone")
        
        self.tabela.column("id", width=50)
        self.tabela.column("nome", width=200)
        self.tabela.column("cpf", width=120)
        self.tabela.column("idade", width=50)
        self.tabela.column("cargo", width=150)
        self.tabela.column("salario", width=100)
        self.tabela.column("telefone", width=120)
        
        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tabela.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.tabela.xview)
        self.tabela.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tabela.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar_y.grid(row=0, column=1, sticky=tk.NS)
        scrollbar_x.grid(row=1, column=0, sticky=tk.EW)
        
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        
        self.tabela.bind("<<TreeviewSelect>>", self.on_select_tabela)
    
    def get_valores_tabela(self, dado):
        return (
            dado.get("id"),
            dado.get("nome"),
            dado.get("cpf") or "",
            dado.get("idade") or "",
            dado.get("cargo"),
            dado.get("salario") or "",
            dado.get("telefone") or ""
        )
    
    def preencher_formulario(self, valores):
        print("\n[DEBUG] === AbaFuncionario.preencher_formulario chamado! ===")
        print(f"[DEBUG] Valores recebidos: {valores}")
        print(f"[DEBUG] item_selecionado ANTES de limpar campos: {self.item_selecionado}")
        # Limpar apenas os campos do formulário, SEM alterar item_selecionado ou seleção da tabela
        self.entry_id.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.entry_cpf.delete(0, tk.END)
        self.entry_idade.delete(0, tk.END)
        self.entry_cargo.delete(0, tk.END)
        self.entry_salario.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        # Agora preencher os campos
        self.entry_id.insert(0, valores[0])
        self.entry_nome.insert(0, valores[1])
        self.entry_cpf.insert(0, valores[2] if valores[2] is not None else "")
        self.entry_idade.insert(0, valores[3] if valores[3] is not None else "")
        self.entry_cargo.insert(0, valores[4] if valores[4] is not None else "")
        self.entry_salario.insert(0, valores[5] if valores[5] is not None else "")
        self.entry_telefone.insert(0, valores[6] if valores[6] is not None else "")
        print(f"[DEBUG] item_selecionado DEPOIS de preencher formulário: {self.item_selecionado}")
        print("[DEBUG] === Fim AbaFuncionario.preencher_formulario ===\n")
    
    def limpar_formulario(self):
        self.entry_id.delete(0, tk.END)
        self.entry_nome.delete(0, tk.END)
        self.entry_cpf.delete(0, tk.END)
        self.entry_idade.delete(0, tk.END)
        self.entry_cargo.delete(0, tk.END)
        self.entry_salario.delete(0, tk.END)
        self.entry_telefone.delete(0, tk.END)
        self.item_selecionado = None
        for item in self.tabela.selection():
            self.tabela.selection_remove(item)
    
    def validar_dados(self):
        if not self.entry_nome.get().strip():
            messagebox.showwarning("Aviso", "Nome é obrigatório!")
            return False
        if not self.entry_cpf.get().strip():
            messagebox.showwarning("Aviso", "CPF é obrigatório!")
            return False
        return True
    
    def get_dados_formulario(self):
        dados = {
            "nome": self.entry_nome.get().strip(),
            "cpf": self.entry_cpf.get().strip(),
            "cargo": self.entry_cargo.get().strip(),
            "telefone": self.entry_telefone.get().strip()
        }
        # Adiciona a idade apenas se o campo não estiver vazio
        idade_valor = self.entry_idade.get().strip()
        if idade_valor:
            dados["idade"] = int(idade_valor)
        # Adiciona o salário apenas se o campo não estiver vazio
        salario_valor = self.entry_salario.get().strip()
        if salario_valor:
            # Tenta converter para float (aceita vírgula ou ponto como separador decimal)
            try:
                salario_valor = salario_valor.replace(",", ".")
                dados["salario"] = float(salario_valor)
            except ValueError:
                pass
        # Apenas adiciona o ID se ele tiver valor
        id_valor = self.entry_id.get().strip()
        if id_valor:
            dados["id"] = int(id_valor)
        return dados


class AbaVeiculo(AbaBase):
    def __init__(self, parent):
        self.clientes = []
        super().__init__(parent, "veiculos")
        self.carregar_clientes()
    
    def setup_layout(self):
        left_frame = ttk.LabelFrame(self.frame, text="Dados do Veículo", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_id = ttk.Entry(left_frame, width=30)
        self.entry_id.grid(row=0, column=1, pady=5)
        
        ttk.Label(left_frame, text="Modelo:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_modelo = ttk.Entry(left_frame, width=30)
        self.entry_modelo.grid(row=1, column=1, pady=5)
        
        ttk.Label(left_frame, text="Marca:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_marca = ttk.Entry(left_frame, width=30)
        self.entry_marca.grid(row=2, column=1, pady=5)
        
        ttk.Label(left_frame, text="Ano:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_ano = ttk.Entry(left_frame, width=30)
        self.entry_ano.grid(row=3, column=1, pady=5)
        
        ttk.Label(left_frame, text="Placa:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.entry_placa = ttk.Entry(left_frame, width=30)
        self.entry_placa.grid(row=4, column=1, pady=5)
        
        ttk.Label(left_frame, text="Quilometragem:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.entry_km = ttk.Entry(left_frame, width=30)
        self.entry_km.grid(row=5, column=1, pady=5)
        
        ttk.Label(left_frame, text="Proprietário (Cliente):").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.combo_cliente = ttk.Combobox(left_frame, width=27, state="readonly")
        self.combo_cliente.grid(row=6, column=1, pady=5)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_frame, text="➕ Cadastrar", command=self.cadastrar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Editar", command=self.editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Excluir", command=self.excluir).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Limpar", command=self.limpar_formulario).pack(side=tk.LEFT, padx=5)
        
        right_frame = ttk.LabelFrame(self.frame, text="Listagem de Veículos", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.tabela = ttk.Treeview(right_frame, columns=("id", "modelo", "marca", "ano", "placa", "km", "cliente"), show="headings", selectmode="browse")
        self.tabela.heading("id", text="ID")
        self.tabela.heading("modelo", text="Modelo")
        self.tabela.heading("marca", text="Marca")
        self.tabela.heading("ano", text="Ano")
        self.tabela.heading("placa", text="Placa")
        self.tabela.heading("km", text="Quilometragem")
        self.tabela.heading("cliente", text="Proprietário")
        
        self.tabela.column("id", width=50)
        self.tabela.column("modelo", width=150)
        self.tabela.column("marca", width=120)
        self.tabela.column("ano", width=60)
        self.tabela.column("placa", width=100)
        self.tabela.column("km", width=100)
        self.tabela.column("cliente", width=150)
        
        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tabela.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.tabela.xview)
        self.tabela.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tabela.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar_y.grid(row=0, column=1, sticky=tk.NS)
        scrollbar_x.grid(row=1, column=0, sticky=tk.EW)
        
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        
        self.tabela.bind("<<TreeviewSelect>>", self.on_select_tabela)
    
    def carregar_clientes(self):
        try:
            response = requests.get(f"{BASE_URL}/clientes", timeout=5)
            response.raise_for_status()
            self.clientes = response.json()
            self.combo_cliente["values"] = [f"{c['id']} - {c['nome']}" for c in self.clientes]
        except Exception:
            pass
    
    def get_valores_tabela(self, dado):
        cliente_nome = ""
        cliente_id = dado.get("cliente_id")
        for c in self.clientes:
            if c["id"] == cliente_id:
                cliente_nome = c["nome"]
                break
        return (
            dado.get("id"),
            dado.get("modelo"),
            dado.get("marca") or "",
            dado.get("ano") or "",
            dado.get("placa"),
            dado.get("quilometragem") or "",
            cliente_nome
        )
    
    def preencher_formulario(self, valores):
        print("\n[DEBUG] === AbaVeiculo.preencher_formulario chamado! ===")
        print(f"[DEBUG] Valores recebidos: {valores}")
        print(f"[DEBUG] item_selecionado ANTES de limpar campos: {self.item_selecionado}")
        # Limpar apenas os campos do formulário, SEM alterar item_selecionado ou seleção da tabela
        self.entry_id.delete(0, tk.END)
        self.entry_modelo.delete(0, tk.END)
        self.entry_marca.delete(0, tk.END)
        self.entry_ano.delete(0, tk.END)
        self.entry_placa.delete(0, tk.END)
        self.entry_km.delete(0, tk.END)
        self.combo_cliente.set("")
        # Agora preencher os campos
        self.entry_id.insert(0, valores[0])
        self.entry_modelo.insert(0, valores[1])
        self.entry_marca.insert(0, valores[2] if valores[2] is not None else "")
        self.entry_ano.insert(0, valores[3] if valores[3] is not None else "")
        self.entry_placa.insert(0, valores[4])
        self.entry_km.insert(0, valores[5] if valores[5] is not None else "")
        
        for i, c in enumerate(self.clientes):
            if c["nome"] == valores[6]:
                self.combo_cliente.current(i)
                break
        print(f"[DEBUG] item_selecionado DEPOIS de preencher formulário: {self.item_selecionado}")
        print("[DEBUG] === Fim AbaVeiculo.preencher_formulario ===\n")
    
    def limpar_formulario(self):
        self.entry_id.delete(0, tk.END)
        self.entry_modelo.delete(0, tk.END)
        self.entry_marca.delete(0, tk.END)
        self.entry_ano.delete(0, tk.END)
        self.entry_placa.delete(0, tk.END)
        self.entry_km.delete(0, tk.END)
        self.combo_cliente.set("")
        self.item_selecionado = None
        for item in self.tabela.selection():
            self.tabela.selection_remove(item)
    
    def validar_dados(self):
        if not self.entry_modelo.get().strip():
            messagebox.showwarning("Aviso", "Modelo é obrigatório!")
            return False
        
        km_str = self.entry_km.get().strip()
        if km_str:
            try:
                km = float(km_str)
                if km < 0:
                    messagebox.showwarning("Aviso", "Quilometragem não pode ser negativa!")
                    return False
            except ValueError:
                messagebox.showwarning("Aviso", "Quilometragem deve ser um número!")
                return False
        
        if not self.combo_cliente.get():
            messagebox.showwarning("Aviso", "Selecione um proprietário!")
            return False
        
        return True
    
    def get_dados_formulario(self):
        cliente_text = self.combo_cliente.get()
        cliente_id = int(cliente_text.split(" - ")[0]) if cliente_text else None
        
        km_str = self.entry_km.get().strip()
        km = float(km_str) if km_str else 0.0
        
        dados = {
            "modelo": self.entry_modelo.get().strip(),
            "marca": self.entry_marca.get().strip(),
            "placa": self.entry_placa.get().strip(),
            "quilometragem": km,
            "cliente_id": cliente_id
        }
        # Apenas adiciona ano se ele tiver valor
        ano_valor = self.entry_ano.get().strip()
        if ano_valor:
            dados["ano"] = int(ano_valor)
        # Apenas adiciona o ID se ele tiver valor
        id_valor = self.entry_id.get().strip()
        if id_valor:
            dados["id"] = int(id_valor)
        return dados


class AbaOrdemServico(AbaBase):
    def __init__(self, parent, aba_cliente, aba_veiculo, aba_funcionario):
        self.aba_cliente = aba_cliente
        self.aba_veiculo = aba_veiculo
        self.aba_funcionario = aba_funcionario
        self.clientes = []
        self.veiculos = []
        self.funcionarios = []
        super().__init__(parent, "ordens")
    
    def setup_layout(self):
        left_frame = ttk.LabelFrame(self.frame, text="Dados da Ordem de Serviço", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        ttk.Label(left_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_id = ttk.Entry(left_frame, width=30)
        self.entry_id.grid(row=0, column=1, pady=5)
        
        ttk.Label(left_frame, text="Data Abertura:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_data_abertura = ttk.Entry(left_frame, width=30)
        self.entry_data_abertura.grid(row=1, column=1, pady=5)
        
        ttk.Label(left_frame, text="Cliente:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.combo_cliente = ttk.Combobox(left_frame, width=27, state="readonly")
        self.combo_cliente.grid(row=2, column=1, pady=5)
        
        ttk.Label(left_frame, text="Veículo:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.combo_veiculo = ttk.Combobox(left_frame, width=27, state="readonly")
        self.combo_veiculo.grid(row=3, column=1, pady=5)
        
        ttk.Label(left_frame, text="Mecânico:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.combo_funcionario = ttk.Combobox(left_frame, width=27, state="readonly")
        self.combo_funcionario.grid(row=4, column=1, pady=5)
        
        ttk.Label(left_frame, text="Status:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.combo_status = ttk.Combobox(left_frame, values=["Aberta", "Em andamento", "Concluída", "Cancelada"], width=27, state="readonly")
        self.combo_status.grid(row=5, column=1, pady=5)
        
        ttk.Label(left_frame, text="Descrição:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.entry_descricao = ttk.Entry(left_frame, width=30)
        self.entry_descricao.grid(row=6, column=1, pady=5)
        
        ttk.Label(left_frame, text="Valor Mão de Obra:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.entry_mao_obra = ttk.Entry(left_frame, width=30)
        self.entry_mao_obra.grid(row=7, column=1, pady=5)
        
        ttk.Label(left_frame, text="Valor Peças:").grid(row=8, column=0, sticky=tk.W, pady=5)
        self.entry_pecas = ttk.Entry(left_frame, width=30)
        self.entry_pecas.grid(row=8, column=1, pady=5)
        
        btn_frame = ttk.Frame(left_frame)
        btn_frame.grid(row=9, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_frame, text="➕ Cadastrar", command=self.cadastrar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Editar", command=self.editar).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Excluir", command=self.excluir).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Limpar", command=self.limpar_formulario).pack(side=tk.LEFT, padx=5)
        
        right_frame = ttk.LabelFrame(self.frame, text="Listagem de Ordens de Serviço", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.tabela = ttk.Treeview(right_frame, columns=("id", "data_abertura", "cliente", "veiculo", "funcionario", "status", "total"), show="headings", selectmode="browse")
        self.tabela.heading("id", text="ID")
        self.tabela.heading("data_abertura", text="Data Abertura")
        self.tabela.heading("cliente", text="Cliente")
        self.tabela.heading("veiculo", text="Veículo")
        self.tabela.heading("funcionario", text="Mecânico")
        self.tabela.heading("status", text="Status")
        self.tabela.heading("total", text="Total")
        
        self.tabela.column("id", width=50)
        self.tabela.column("data_abertura", width=120)
        self.tabela.column("cliente", width=150)
        self.tabela.column("veiculo", width=150)
        self.tabela.column("funcionario", width=150)
        self.tabela.column("status", width=80)
        self.tabela.column("total", width=100)
        
        scrollbar_y = ttk.Scrollbar(right_frame, orient=tk.VERTICAL, command=self.tabela.yview)
        scrollbar_x = ttk.Scrollbar(right_frame, orient=tk.HORIZONTAL, command=self.tabela.xview)
        self.tabela.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tabela.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar_y.grid(row=0, column=1, sticky=tk.NS)
        scrollbar_x.grid(row=1, column=0, sticky=tk.EW)
        
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        
        self.tabela.bind("<<TreeviewSelect>>", self.on_select_tabela)
        
        self.limpar_formulario()
    
    def carregar_dados_combos(self):
        try:
            response_clientes = requests.get(f"{BASE_URL}/clientes", timeout=5)
            response_clientes.raise_for_status()
            self.clientes = response_clientes.json()
            self.combo_cliente["values"] = [f"{c['id']} - {c['nome']}" for c in self.clientes]
            
            response_veiculos = requests.get(f"{BASE_URL}/veiculos", timeout=5)
            response_veiculos.raise_for_status()
            self.veiculos = response_veiculos.json()
            self.combo_veiculo["values"] = [f"{v['id']} - {v['modelo']}" for v in self.veiculos]
            
            response_funcionarios = requests.get(f"{BASE_URL}/funcionarios", timeout=5)
            response_funcionarios.raise_for_status()
            self.funcionarios = response_funcionarios.json()
            self.combo_funcionario["values"] = [f"{f['id']} - {f['nome']}" for f in self.funcionarios]
        except Exception:
            pass
    
    def get_valores_tabela(self, dado):
        cliente_nome = ""
        for c in self.clientes:
            if c["id"] == dado.get("cliente_id"):
                cliente_nome = c["nome"]
                break
        
        veiculo_modelo = ""
        for v in self.veiculos:
            if v["id"] == dado.get("veiculo_id"):
                veiculo_modelo = v["modelo"]
                break
        
        funcionario_nome = ""
        func_id = dado.get("funcionario_id")
        if func_id:
            for f in self.funcionarios:
                if f["id"] == func_id:
                    funcionario_nome = f["nome"]
                    break
        
        total = (dado.get("valor_mao_de_obra", 0) or 0) + (dado.get("valor_pecas", 0) or 0)
        
        return (dado.get("id"), dado.get("data_entrada"), cliente_nome, veiculo_modelo, funcionario_nome, dado.get("status"), f"R$ {total:.2f}")
    
    def preencher_formulario(self, valores):
        print("\n[DEBUG] === AbaOrdemServico.preencher_formulario chamado! ===")
        print(f"[DEBUG] Valores recebidos: {valores}")
        print(f"[DEBUG] item_selecionado ANTES de limpar campos: {self.item_selecionado}")
        # Limpar apenas os campos do formulário, SEM alterar item_selecionado ou seleção da tabela
        self.entry_id.delete(0, tk.END)
        self.entry_data_abertura.delete(0, tk.END)
        self.combo_cliente.set("")
        self.combo_veiculo.set("")
        self.combo_funcionario.set("")
        self.combo_status.set("Aberta")
        self.entry_descricao.delete(0, tk.END)
        self.entry_mao_obra.delete(0, tk.END)
        self.entry_pecas.delete(0, tk.END)
        # Agora preencher os campos
        self.entry_id.insert(0, valores[0])
        self.entry_data_abertura.insert(0, valores[1])
        self.combo_status.set(valores[5])
        
        for i, c in enumerate(self.clientes):
            if c["nome"] == valores[2]:
                self.combo_cliente.current(i)
                break
        
        for i, v in enumerate(self.veiculos):
            if v["modelo"] == valores[3]:
                self.combo_veiculo.current(i)
                break
        
        if valores[4]:
            for i, f in enumerate(self.funcionarios):
                if f["nome"] == valores[4]:
                    self.combo_funcionario.current(i)
                    break
        
        ordem_id = valores[0]
        for ordem in self.dados:
            if ordem["id"] == ordem_id:
                self.entry_descricao.insert(0, ordem.get("descricao_problema", ""))
                self.entry_mao_obra.insert(0, str(ordem.get("valor_mao_de_obra", 0.0)).replace('.', ','))
                self.entry_pecas.insert(0, str(ordem.get("valor_pecas", 0.0)).replace('.', ','))
                break
        print(f"[DEBUG] item_selecionado DEPOIS de preencher formulário: {self.item_selecionado}")
        print("[DEBUG] === Fim AbaOrdemServico.preencher_formulario ===\n")
    
    def limpar_formulario(self):
        self.entry_id.delete(0, tk.END)
        self.entry_data_abertura.delete(0, tk.END)
        self.combo_cliente.set("")
        self.combo_veiculo.set("")
        self.combo_funcionario.set("")
        self.combo_status.set("Aberta")
        self.entry_descricao.delete(0, tk.END)
        self.entry_mao_obra.delete(0, tk.END)
        self.entry_pecas.delete(0, tk.END)
        self.item_selecionado = None
        for item in self.tabela.selection():
            self.tabela.selection_remove(item)
    
    def validar_dados(self):
        if not self.entry_descricao.get().strip():
            messagebox.showwarning("Aviso", "A descrição do problema é obrigatória!")
            return False
        if not self.entry_data_abertura.get().strip():
            messagebox.showwarning("Aviso", "A data de abertura é obrigatória!")
            return False
        if not self.combo_cliente.get():
            messagebox.showwarning("Aviso", "Selecione um cliente!")
            return False
        if not self.combo_veiculo.get():
            messagebox.showwarning("Aviso", "Selecione um veículo!")
            return False
        
        try:
            if self.entry_mao_obra.get().strip():
                float(self.entry_mao_obra.get().replace(',', '.'))
            if self.entry_pecas.get().strip():
                float(self.entry_pecas.get().replace(',', '.'))
        except ValueError:
            messagebox.showwarning("Aviso", "Valores monetários devem ser números!")
            return False
        
        return True
    
    def get_dados_formulario(self):
        cliente_text = self.combo_cliente.get()
        cliente_id = int(cliente_text.split(" - ")[0]) if cliente_text else None
        
        veiculo_text = self.combo_veiculo.get()
        veiculo_id = int(veiculo_text.split(" - ")[0]) if veiculo_text else None
        
        func_text = self.combo_funcionario.get()
        func_id = int(func_text.split(" - ")[0]) if func_text else None
        
        mao_obra_str = self.entry_mao_obra.get().strip()
        mao_obra = float(mao_obra_str.replace(',', '.')) if mao_obra_str else 0.0
        
        pecas_str = self.entry_pecas.get().strip()
        pecas = float(pecas_str.replace(',', '.')) if pecas_str else 0.0
        
        dados = {
            "data_entrada": self.entry_data_abertura.get().strip(),
            "cliente_id": cliente_id,
            "veiculo_id": veiculo_id,
            "status": self.combo_status.get(),
            "descricao_problema": self.entry_descricao.get().strip(),
            "valor_mao_de_obra": mao_obra,
            "valor_pecas": pecas
        }
        # Apenas adiciona funcionario_id se ele não for None
        if func_id is not None:
            dados["funcionario_id"] = func_id
        # Apenas adiciona o ID se ele tiver valor
        id_valor = self.entry_id.get().strip()
        if id_valor:
            dados["id"] = int(id_valor)
        return dados


def main():
    root = tk.Tk()
    app = OficinaApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

