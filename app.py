import sqlite3
import os
from flask import Flask, render_template_string, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'chave_secreta_controle_vendas_prod_v3_dark'
DB_FILE = 'sistema_vendas.db'

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL, cost REAL NOT NULL, price REAL NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS sales (id INTEGER PRIMARY KEY AUTOINCREMENT, total_amount REAL NOT NULL, total_profit REAL NOT NULL, sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS sale_items (id INTEGER PRIMARY KEY AUTOINCREMENT, sale_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL, unit_price REAL NOT NULL, unit_cost REAL NOT NULL, total_item REAL NOT NULL, profit REAL NOT NULL, FOREIGN KEY (sale_id) REFERENCES sales (id) ON DELETE CASCADE, FOREIGN KEY (product_id) REFERENCES products (id))''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS adjustments (id INTEGER PRIMARY KEY AUTOINCREMENT, extra_expenses REAL DEFAULT 0, taxes REAL DEFAULT 0)''')
    
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('admin', generate_password_hash('admin123')))
        
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        initial_products = [('COOKIE TRADICIONAL', 6.00, 10.00), ('BROWNIE TRADICIONAL', 6.00, 12.00), ('BROWNIE RECHEADO', 6.00, 12.00)]
        cursor.executemany("INSERT INTO products (name, cost, price) VALUES (?, ?, ?)", initial_products)
        
    cursor.execute("SELECT COUNT(*) FROM adjustments")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO adjustments (extra_expenses, taxes) VALUES (0, 0)")
        
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Sessão expirada ou não iniciada.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ==========================================
# TEMPLATES HTML (TEMA DARK PROFISSIONAL)
# ==========================================

BASE_HTML = """
<!DOCTYPE html>
<html lang="pt-BR" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sistema de Vendas | Enterprise</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body { font-family: 'Inter', sans-serif; }
        /* Custom Scrollbar for Dark Theme */
        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: #1f2937; }
        ::-webkit-scrollbar-thumb { background: #4b5563; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #6b7280; }
    </style>
</head>
<body class="bg-gray-900 text-gray-200 min-h-screen flex flex-col antialiased">
    {% if session.get('user_id') %}
    <nav class="bg-gray-800 border-b border-gray-700 shadow-sm sticky top-0 z-50">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex items-center justify-between h-16">
                <div class="flex items-center space-x-3 text-gray-100">
                    <i class="fa-solid fa-chart-line text-blue-500 text-xl"></i>
                    <span class="font-semibold text-lg tracking-tight">GestorFinance</span>
                </div>
                <div class="flex items-center space-x-2">
                    <a href="{{ url_for('dashboard') }}" class="px-3 py-2 rounded-md text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-700 transition"><i class="fa-solid fa-chart-simple w-5"></i> Dashboard</a>
                    <a href="{{ url_for('vendas') }}" class="px-3 py-2 rounded-md text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-700 transition"><i class="fa-solid fa-file-invoice-dollar w-5"></i> Vendas</a>
                    <a href="{{ url_for('produtos') }}" class="px-3 py-2 rounded-md text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-700 transition"><i class="fa-solid fa-cube w-5"></i> Produtos</a>
                    <a href="{{ url_for('ajustes') }}" class="px-3 py-2 rounded-md text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-700 transition"><i class="fa-solid fa-gear w-5"></i> Ajustes</a>
                    <div class="h-6 w-px bg-gray-600 mx-2"></div>
                    <a href="{{ url_for('logout') }}" class="text-gray-400 hover:text-red-400 px-2 py-2 rounded-md text-sm font-medium transition"><i class="fa-solid fa-arrow-right-from-bracket"></i></a>
                </div>
            </div>
        </div>
    </nav>
    {% endif %}

    <main class="flex-grow max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, message in messages %}
              <div class="mb-6 p-4 rounded-lg text-sm font-medium shadow-sm flex items-center 
                {% if category == 'error' %}bg-red-900/30 text-red-400 border border-red-800/50
                {% elif category == 'success' %}bg-emerald-900/30 text-emerald-400 border border-emerald-800/50
                {% else %}bg-blue-900/30 text-blue-400 border border-blue-800/50{% endif %}">
                <i class="fa-solid fa-circle-info mr-2"></i> {{ message }}
              </div>
            {% endfor %}
          {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </main>
</body>
</html>
"""

LOGIN_HTML = BASE_HTML.replace('{% block content %}{% endblock %}', """
<div class="flex items-center justify-center h-[80vh]">
    <div class="bg-gray-800 p-8 rounded-xl shadow-2xl w-full max-w-md border border-gray-700">
        <div class="text-center mb-8">
            <div class="inline-flex items-center justify-center w-12 h-12 rounded-full bg-gray-700 mb-4">
                <i class="fa-solid fa-lock text-gray-300 text-xl"></i>
            </div>
            <h2 class="text-2xl font-semibold text-gray-100">Acesso Restrito</h2>
            <p class="text-gray-400 text-sm mt-1">Insira suas credenciais corporativas</p>
        </div>
        <form method="POST" action="{{ url_for('login') }}" class="space-y-5">
            <div>
                <label class="block text-sm font-medium text-gray-300 mb-1">Usuário</label>
                <input type="text" name="username" required class="w-full p-2.5 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-100 placeholder-gray-500 outline-none transition">
            </div>
            <div>
                <label class="block text-sm font-medium text-gray-300 mb-1">Senha</label>
                <input type="password" name="password" required class="w-full p-2.5 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-gray-100 placeholder-gray-500 outline-none transition">
            </div>
            <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 rounded-lg transition shadow-md mt-2">Autenticar</button>
        </form>
    </div>
</div>
""")

DASHBOARD_HTML = BASE_HTML.replace('{% block content %}{% endblock %}', """
<div class="space-y-6">
    <div class="flex justify-between items-end mb-2">
        <div>
            <h1 class="text-2xl font-bold text-gray-100">Dashboard de Resultados</h1>
            <p class="text-sm text-gray-400 mt-1">Visão analítica consolidada do sistema.</p>
        </div>
    </div>

    <!-- Cards de KPIs -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <div class="bg-gray-800 p-5 rounded-xl border border-gray-700 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 p-4 opacity-10"><i class="fa-solid fa-wallet text-4xl"></i></div>
            <p class="text-xs text-gray-400 uppercase font-semibold tracking-wider">Faturamento</p>
            <p class="text-2xl font-bold text-gray-100 mt-2">R$ {{ "%.2f"|format(metrics.faturamento) }}</p>
        </div>
        <div class="bg-gray-800 p-5 rounded-xl border border-gray-700 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 p-4 opacity-10"><i class="fa-solid fa-arrow-trend-down text-4xl"></i></div>
            <p class="text-xs text-gray-400 uppercase font-semibold tracking-wider">Custo Total</p>
            <p class="text-2xl font-bold text-red-400 mt-2">R$ {{ "%.2f"|format(metrics.custo_total) }}</p>
        </div>
        <div class="bg-gray-800 p-5 rounded-xl border border-gray-700 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 p-4 opacity-10"><i class="fa-solid fa-arrow-trend-up text-4xl"></i></div>
            <p class="text-xs text-gray-400 uppercase font-semibold tracking-wider">Lucro Real</p>
            <p class="text-2xl font-bold text-emerald-400 mt-2">R$ {{ "%.2f"|format(metrics.lucro_real) }}</p>
        </div>
        <div class="bg-gray-800 p-5 rounded-xl border border-gray-700 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 p-4 opacity-10"><i class="fa-solid fa-box-open text-4xl"></i></div>
            <p class="text-xs text-gray-400 uppercase font-semibold tracking-wider">Un. Vendidas</p>
            <p class="text-2xl font-bold text-blue-400 mt-2">{{ metrics.unidades_total }}</p>
        </div>
        <div class="bg-gray-800 p-5 rounded-xl border border-gray-700 shadow-sm relative overflow-hidden">
            <div class="absolute top-0 right-0 p-4 opacity-10"><i class="fa-solid fa-receipt text-4xl"></i></div>
            <p class="text-xs text-gray-400 uppercase font-semibold tracking-wider">Nº Pedidos</p>
            <p class="text-2xl font-bold text-purple-400 mt-2">{{ metrics.num_vendas }}</p>
        </div>
    </div>

    <!-- Tabela de Desempenho -->
    <div class="bg-gray-800 rounded-xl border border-gray-700 shadow-sm overflow-hidden mt-6">
        <div class="p-4 border-b border-gray-700 flex justify-between items-center bg-gray-800/50">
            <h3 class="font-semibold text-gray-200">Análise de Performance por Produto</h3>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left text-sm text-gray-300">
                <thead class="bg-gray-900/50 text-gray-400 uppercase text-xs tracking-wider">
                    <tr>
                        <th class="p-4 font-medium">Produto</th>
                        <th class="p-4 font-medium text-center">Unidades</th>
                        <th class="p-4 font-medium text-right">Faturamento</th>
                        <th class="p-4 font-medium text-right">Custo</th>
                        <th class="p-4 font-medium text-right">Lucro Bruto</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-700">
                    {% for row in prod_performance %}
                    <tr class="hover:bg-gray-700/30 transition-colors">
                        <td class="p-4 font-medium text-gray-200">{{ row.name }}</td>
                        <td class="p-4 text-center">{{ row.units }}</td>
                        <td class="p-4 text-right">R$ {{ "%.2f"|format(row.revenue) }}</td>
                        <td class="p-4 text-right text-red-400/80">R$ {{ "%.2f"|format(row.cost) }}</td>
                        <td class="p-4 text-right font-medium text-emerald-400">R$ {{ "%.2f"|format(row.profit) }}</td>
                    </tr>
                    {% else %}
                    <tr><td colspan="5" class="p-6 text-center text-gray-500">Sem dados registrados no período.</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
""")

PRODUTOS_HTML = BASE_HTML.replace('{% block content %}{% endblock %}', """
<div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
    <!-- Formulário Cadastro -->
    <div class="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-sm h-fit">
        <h2 class="text-lg font-semibold text-gray-100 mb-5 flex items-center"><i class="fa-solid fa-plus mr-2 text-blue-500"></i> Cadastrar Produto</h2>
        <form method="POST" action="{{ url_for('produtos') }}" class="space-y-4">
            <div>
                <label class="block text-sm font-medium text-gray-400 mb-1">Descrição do Produto</label>
                <input type="text" name="name" required class="w-full p-2.5 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 text-gray-100 outline-none">
            </div>
            <div class="grid grid-cols-2 gap-4">
                <div>
                    <label class="block text-sm font-medium text-gray-400 mb-1">Custo (R$)</label>
                    <input type="number" step="0.01" name="cost" required class="w-full p-2.5 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 text-gray-100 outline-none">
                </div>
                <div>
                    <label class="block text-sm font-medium text-gray-400 mb-1">Venda (R$)</label>
                    <input type="number" step="0.01" name="price" required class="w-full p-2.5 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 text-gray-100 outline-none">
                </div>
            </div>
            <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2.5 rounded-lg transition mt-2">Salvar no Catálogo</button>
        </form>
    </div>

    <!-- Tabela Produtos -->
    <div class="lg:col-span-2 bg-gray-800 rounded-xl border border-gray-700 shadow-sm overflow-hidden">
        <div class="p-4 border-b border-gray-700 bg-gray-800/50">
            <h3 class="font-semibold text-gray-200">Catálogo Ativo</h3>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left text-sm text-gray-300">
                <thead class="bg-gray-900/50 text-gray-400 uppercase text-xs tracking-wider">
                    <tr>
                        <th class="p-4 font-medium">Produto</th>
                        <th class="p-4 font-medium text-right">Custo Base</th>
                        <th class="p-4 font-medium text-right">Preço Final</th>
                        <th class="p-4 font-medium text-center">Ações</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-700">
                    {% for p in products %}
                    <tr class="hover:bg-gray-700/30 transition-colors">
                        <td class="p-4 font-medium text-gray-200">{{ p.name }}</td>
                        <td class="p-4 text-right text-gray-400">R$ {{ "%.2f"|format(p.cost) }}</td>
                        <td class="p-4 text-right font-medium text-gray-200">R$ {{ "%.2f"|format(p.price) }}</td>
                        <td class="p-4 text-center">
                            <form method="POST" action="{{ url_for('excluir_produto', id=p.id) }}" onsubmit="return confirm('Confirmar exclusão definitiva do produto?');" class="inline">
                                <button type="submit" class="text-gray-500 hover:text-red-400 transition" title="Remover"><i class="fa-solid fa-trash-can"></i></button>
                            </form>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
""")

VENDAS_HTML = BASE_HTML.replace('{% block content %}{% endblock %}', """
<div class="grid grid-cols-1 xl:grid-cols-3 gap-6 items-start">
    
    <!-- COLUNA ESQUERDA: Produtos e Histórico (Ocupa 2/3 da tela) -->
    <div class="xl:col-span-2 flex flex-col gap-6">
        
        <!-- Painel de Seleção de Produtos (PDV) -->
        <div class="bg-gray-800 rounded-xl border border-gray-700 shadow-sm overflow-hidden">
            <div class="p-4 border-b border-gray-700 bg-gray-800/50 flex justify-between items-center">
                <h2 class="text-lg font-semibold text-gray-100 flex items-center">
                    <i class="fa-solid fa-box-open mr-2 text-blue-500"></i> Produtos Disponíveis
                </h2>
                <span class="text-xs text-gray-400 bg-gray-900 px-2 py-1 rounded border border-gray-700">Clique para adicionar</span>
            </div>
            
            <div class="p-4 grid grid-cols-2 sm:grid-cols-3 gap-4 max-h-[400px] overflow-y-auto">
                {% for p in products %}
                <button type="button" onclick="addToCart({{ p.id }}, '{{ p.name }}', {{ p.price }})" class="bg-gray-900 border border-gray-700 hover:border-blue-500 hover:bg-gray-800 transition-all rounded-xl p-4 text-left group flex flex-col h-full relative overflow-hidden shadow-sm">
                    <div class="absolute inset-0 bg-blue-500/5 opacity-0 group-hover:opacity-100 transition-opacity"></div>
                    <span class="font-medium text-gray-200 text-sm mb-3 group-hover:text-blue-400 transition-colors">{{ p.name }}</span>
                    <div class="mt-auto flex justify-between items-end">
                        <span class="text-gray-500 text-xs font-medium">Preço base</span>
                        <span class="text-gray-100 font-bold">R$ {{ "%.2f"|format(p.price) }}</span>
                    </div>
                </button>
                {% else %}
                <div class="col-span-full text-center text-gray-500 py-8 flex flex-col items-center">
                    <i class="fa-solid fa-box-archive text-3xl mb-3 opacity-50"></i>
                    <p>Nenhum produto cadastrado.</p>
                    <a href="{{ url_for('produtos') }}" class="text-blue-500 hover:underline mt-2 text-sm">Ir para cadastro</a>
                </div>
                {% endfor %}
            </div>
        </div>

        <!-- Tabela Histórico -->
        <div class="bg-gray-800 rounded-xl border border-gray-700 shadow-sm overflow-hidden">
            <div class="p-4 border-b border-gray-700 bg-gray-800/50">
                <h3 class="font-semibold text-gray-200">Livro de Registros (Pedidos Anteriores)</h3>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-left text-sm text-gray-300">
                    <thead class="bg-gray-900/50 text-gray-400 uppercase text-xs tracking-wider">
                        <tr>
                            <th class="p-4 font-medium">ID</th>
                            <th class="p-4 font-medium">Data</th>
                            <th class="p-4 font-medium">Composição</th>
                            <th class="p-4 font-medium text-right">Total</th>
                            <th class="p-4 font-medium text-center">Ações</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-700">
                        {% for s in sales %}
                        <tr class="hover:bg-gray-700/30 transition-colors">
                            <td class="p-4 text-gray-500 font-mono text-xs">#{{ "%04d"|format(s.id) }}</td>
                            <td class="p-4 text-gray-400 text-xs">{{ s.sale_date[:10] }}</td>
                            <td class="p-4 text-gray-400 text-xs leading-relaxed max-w-xs">{{ s.items_summary }}</td>
                            <td class="p-4 text-right font-medium text-gray-200">R$ {{ "%.2f"|format(s.total_amount) }}</td>
                            <td class="p-4 text-center">
                                <form method="POST" action="{{ url_for('excluir_venda', id=s.id) }}" onsubmit="return confirm('Estornar este pedido e remover do relatório?');" class="inline">
                                    <button type="submit" class="text-gray-500 hover:text-red-400 transition" title="Estornar"><i class="fa-solid fa-rotate-left"></i></button>
                                </form>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="5" class="p-8 text-center text-gray-500">Nenhum pedido processado ainda.</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- COLUNA DIREITA: Carrinho do Pedido Atual (Ocupa 1/3 da tela e fica fixo) -->
    <div class="xl:col-span-1 bg-gray-800 rounded-xl border border-gray-700 shadow-sm sticky top-20 flex flex-col" style="max-height: calc(100vh - 100px);">
        <div class="p-4 border-b border-gray-700 bg-gray-800/50 flex justify-between items-center">
            <h2 class="text-lg font-semibold text-gray-100 flex items-center">
                <i class="fa-solid fa-cart-shopping mr-2 text-emerald-500"></i> Pedido Atual
            </h2>
            <button type="button" onclick="clearCart()" class="text-xs text-red-400 hover:text-red-300 transition" id="clearBtn" style="display:none;">Limpar</button>
        </div>
        
        <form method="POST" action="{{ url_for('vendas') }}" id="posForm" class="flex flex-col flex-grow overflow-hidden">
            
            <!-- Lista de Itens do Carrinho -->
            <div id="cartItems" class="p-4 space-y-3 overflow-y-auto flex-grow min-h-[250px]">
                <!-- Estado Vazio (Placeholder) -->
                <div id="emptyCart" class="flex flex-col items-center justify-center h-full text-gray-500 space-y-3 py-12">
                    <div class="w-16 h-16 rounded-full bg-gray-900 flex items-center justify-center">
                        <i class="fa-solid fa-basket-shopping text-2xl text-gray-600"></i>
                    </div>
                    <p class="text-sm font-medium">O pedido está vazio</p>
                    <p class="text-xs text-gray-600">Selecione produtos ao lado</p>
                </div>
            </div>

            <!-- Resumo Financeiro e Botão de Submit -->
            <div class="p-5 border-t border-gray-700 bg-gray-900 mt-auto">
                <div class="flex justify-between items-center mb-1">
                    <span class="text-gray-400 text-sm">Subtotal</span>
                    <span class="text-gray-300 font-medium" id="cartSubtotal">R$ 0,00</span>
                </div>
                <div class="flex justify-between items-center mb-5">
                    <span class="text-gray-200 font-medium text-lg">Total do Pedido</span>
                    <span class="text-2xl font-bold text-emerald-400" id="cartTotal">R$ 0,00</span>
                </div>
                
                <button type="submit" id="submitBtn" disabled class="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:text-gray-500 disabled:cursor-not-allowed text-white font-medium py-3.5 rounded-lg transition shadow-lg flex justify-center items-center">
                    <i class="fa-solid fa-check mr-2"></i> Finalizar Venda
                </button>
            </div>
        </form>
    </div>
</div>

<script>
    let cart = {};

    function addToCart(id, name, price) {
        if (cart[id]) {
            cart[id].qty += 1;
        } else {
            cart[id] = { name: name, price: parseFloat(price), qty: 1 };
        }
        renderCart();
    }

    function updateQty(id, delta) {
        if (cart[id]) {
            cart[id].qty += delta;
            if (cart[id].qty <= 0) {
                delete cart[id];
            }
            renderCart();
        }
    }

    function updatePrice(id, inputElement) {
        let newPrice = parseFloat(inputElement.value.replace(',', '.'));
        if (!isNaN(newPrice) && newPrice >= 0) {
            cart[id].price = newPrice;
        }
        renderCart();
    }
    
    function clearCart() {
        if(confirm('Tem certeza que deseja limpar o pedido atual?')) {
            cart = {};
            renderCart();
        }
    }

    function renderCart() {
        const container = document.getElementById('cartItems');
        const emptyState = document.getElementById('emptyCart');
        const submitBtn = document.getElementById('submitBtn');
        const clearBtn = document.getElementById('clearBtn');
        
        // Remove os itens atuais para redesenhar, mantendo o emptyState
        const items = container.querySelectorAll('.cart-item');
        items.forEach(item => item.remove());

        const productIds = Object.keys(cart);
        
        if (productIds.length === 0) {
            emptyState.style.display = 'flex';
            submitBtn.disabled = true;
            clearBtn.style.display = 'none';
            document.getElementById('cartSubtotal').innerText = 'R$ 0,00';
            document.getElementById('cartTotal').innerText = 'R$ 0,00';
            return;
        }

        emptyState.style.display = 'none';
        submitBtn.disabled = false;
        clearBtn.style.display = 'block';
        
        let total = 0;

        productIds.forEach(id => {
            const item = cart[id];
            const itemTotal = item.price * item.qty;
            total += itemTotal;

            const div = document.createElement('div');
            div.className = 'cart-item flex flex-col bg-gray-900 border border-gray-700 rounded-lg p-3 relative shadow-sm transition-all';
            
            div.innerHTML = `
                <div class="flex justify-between items-start mb-3">
                    <span class="font-medium text-gray-200 text-sm pr-6 leading-tight">${item.name}</span>
                    <button type="button" onclick="updateQty(${id}, -999)" class="absolute top-3 right-3 text-gray-500 hover:text-red-400 transition">
                        <i class="fa-solid fa-trash-can text-xs"></i>
                    </button>
                </div>
                <div class="flex justify-between items-end">
                    <div class="flex items-center bg-gray-800 rounded-md border border-gray-600 p-0.5">
                        <button type="button" onclick="updateQty(${id}, -1)" class="w-7 h-7 flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-700 rounded transition"><i class="fa-solid fa-minus text-xs"></i></button>
                        <span class="text-sm font-medium text-gray-200 w-8 text-center">${item.qty}</span>
                        <button type="button" onclick="updateQty(${id}, 1)" class="w-7 h-7 flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-700 rounded transition"><i class="fa-solid fa-plus text-xs"></i></button>
                    </div>
                    <div class="flex flex-col items-end">
                        <div class="flex items-center text-gray-400 text-xs mb-1">
                            <span>R$</span>
                            <input type="number" step="0.01" value="${item.price.toFixed(2)}" onchange="updatePrice(${id}, this)" class="w-16 bg-transparent text-right text-gray-300 border-b border-gray-600 hover:border-blue-500 focus:border-blue-500 outline-none ml-1 transition">
                        </div>
                        <span class="font-bold text-blue-400 text-sm">R$ ${itemTotal.toFixed(2).replace('.', ',')}</span>
                    </div>
                </div>
                
                <!-- Inputs Ocultos para o Flask (Python) receber os dados -->
                <input type="hidden" name="product_id[]" value="${id}">
                <input type="hidden" name="quantity[]" value="${item.qty}">
                <input type="hidden" name="unit_price[]" value="${item.price.toFixed(2)}">
            `;
            container.appendChild(div);
        });

        const formattedTotal = `R$ ${total.toFixed(2).replace('.', ',')}`;
        document.getElementById('cartSubtotal').innerText = formattedTotal;
        document.getElementById('cartTotal').innerText = formattedTotal;
    }
</script>
""")

AJUSTES_HTML = BASE_HTML.replace('{% block content %}{% endblock %}', """
<div class="max-w-xl mx-auto bg-gray-800 p-8 rounded-xl border border-gray-700 shadow-sm mt-8">
    <div class="mb-6 pb-4 border-b border-gray-700 flex items-center">
        <div class="w-10 h-10 rounded bg-gray-700 flex items-center justify-center mr-4">
            <i class="fa-solid fa-sliders text-gray-300"></i>
        </div>
        <div>
            <h2 class="text-xl font-bold text-gray-100">Parâmetros Financeiros</h2>
            <p class="text-sm text-gray-400 mt-1">Defina deduções para apuração do Lucro Real.</p>
        </div>
    </div>
    <form method="POST" action="{{ url_for('ajustes') }}" class="space-y-5">
        <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Despesas Administrativas/Extras (R$)</label>
            <input type="number" step="0.01" name="extra_expenses" value="{{ adjustments.extra_expenses }}" required class="w-full p-3 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 text-gray-100 outline-none transition">
        </div>
        <div>
            <label class="block text-sm font-medium text-gray-300 mb-1">Impostos e Taxas (R$)</label>
            <input type="number" step="0.01" name="taxes" value="{{ adjustments.taxes }}" required class="w-full p-3 bg-gray-900 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 text-gray-100 outline-none transition">
        </div>
        <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-3 rounded-lg transition shadow mt-4">Salvar Configurações</button>
    </form>VENDAS_HTML = 
</div>
""")

# ==========================================
# ROTAS DO SISTEMA
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (request.form['username'],)).fetchone()
        if user and check_password_hash(user['password_hash'], request.form['password']):
            session['user_id'] = user['id']
            return redirect(url_for('dashboard'))
        flash('Credenciais inválidas.', 'error')
    return render_template_string(LOGIN_HTML)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    
    sales_header = conn.execute("SELECT COALESCE(SUM(total_amount), 0) as fat, COALESCE(SUM(total_profit), 0) as lucro, COUNT(id) as qtd FROM sales").fetchone()
    sales_items = conn.execute("SELECT COALESCE(SUM(quantity * unit_cost), 0) as custo, COALESCE(SUM(quantity), 0) as un FROM sale_items").fetchone()
    adj = conn.execute("SELECT extra_expenses, taxes FROM adjustments LIMIT 1").fetchone()
    
    faturamento = sales_header['fat']
    custo_total = sales_items['custo']
    lucro_bruto = sales_header['lucro']
    lucro_real = lucro_bruto - (adj['extra_expenses'] + adj['taxes'])
    
    metrics = {
        'faturamento': faturamento,
        'custo_total': custo_total,
        'lucro_real': lucro_real,
        'unidades_total': sales_items['un'],
        'num_vendas': sales_header['qtd']
    }
    
    prod_performance = conn.execute("""
        SELECT p.name, 
               COALESCE(SUM(si.quantity), 0) as units, 
               COALESCE(SUM(si.total_item), 0) as revenue,
               COALESCE(SUM(si.quantity * si.unit_cost), 0) as cost, 
               COALESCE(SUM(si.profit), 0) as profit
        FROM products p
        LEFT JOIN sale_items si ON p.id = si.product_id
        GROUP BY p.id ORDER BY units DESC
    """).fetchall()
    
    conn.close()
    return render_template_string(DASHBOARD_HTML, metrics=metrics, prod_performance=prod_performance)


@app.route('/vendas', methods=['GET', 'POST'])
@login_required
def vendas():
    conn = get_db()
    if request.method == 'POST':
        product_ids = request.form.getlist('product_id[]')
        quantities = request.form.getlist('quantity[]')
        unit_prices = request.form.getlist('unit_price[]')
        
        if not product_ids:
            flash('Informe ao menos um produto no pedido.', 'error')
            return redirect(url_for('vendas'))
            
        cursor = conn.cursor()
        cursor.execute("INSERT INTO sales (total_amount, total_profit) VALUES (0, 0)")
        sale_id = cursor.lastrowid
        
        total_amount = 0
        total_profit = 0
        
        for i in range(len(product_ids)):
            p_id = int(product_ids[i])
            qty = int(quantities[i])
            u_price = float(unit_prices[i])
            
            product = conn.execute("SELECT cost FROM products WHERE id = ?", (p_id,)).fetchone()
            if product:
                u_cost = product['cost']
                t_item = qty * u_price
                i_profit = (u_price - u_cost) * qty
                
                cursor.execute("""
                    INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, unit_cost, total_item, profit)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (sale_id, p_id, qty, u_price, u_cost, t_item, i_profit))
                
                total_amount += t_item
                total_profit += i_profit
                
        cursor.execute("UPDATE sales SET total_amount = ?, total_profit = ? WHERE id = ?", (total_amount, total_profit, sale_id))
        conn.commit()
        flash('Pedido processado e salvo no livro de registros.', 'success')
        return redirect(url_for('vendas'))
        
    sales = conn.execute("""
        SELECT s.id, s.sale_date, s.total_amount, s.total_profit,
               GROUP_CONCAT(si.quantity || 'x ' || p.name, ' • ') as items_summary
        FROM sales s
        LEFT JOIN sale_items si ON s.id = si.sale_id
        LEFT JOIN products p ON si.product_id = p.id
        GROUP BY s.id ORDER BY s.sale_date DESC
    """).fetchall()
    
    products = conn.execute("SELECT * FROM products ORDER BY name ASC").fetchall()
    conn.close()
    return render_template_string(VENDAS_HTML, sales=sales, products=products)

@app.route('/vendas/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_venda(id):
    conn = get_db()
    conn.execute("DELETE FROM sale_items WHERE sale_id = ?", (id,))
    conn.execute("DELETE FROM sales WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Estorno de pedido realizado.', 'info')
    return redirect(url_for('vendas'))

@app.route('/produtos', methods=['GET', 'POST'])
@login_required
def produtos():
    conn = get_db()
    if request.method == 'POST':
        try:
            conn.execute("INSERT INTO products (name, cost, price) VALUES (?, ?, ?)", 
                         (request.form['name'].strip().upper(), float(request.form['cost']), float(request.form['price'])))
            conn.commit()
            flash('Novo produto adicionado ao catálogo.', 'success')
        except sqlite3.IntegrityError:
            flash('Erro: Já existe um produto com esta descrição.', 'error')
        return redirect(url_for('produtos'))
        
    products = conn.execute("SELECT * FROM products ORDER BY name ASC").fetchall()
    conn.close()
    return render_template_string(PRODUTOS_HTML, products=products)

@app.route('/produtos/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_produto(id):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('produtos'))

@app.route('/ajustes', methods=['GET', 'POST'])
@login_required
def ajustes():
    conn = get_db()
    if request.method == 'POST':
        conn.execute("UPDATE adjustments SET extra_expenses = ?, taxes = ? WHERE id = 1", 
                     (float(request.form['extra_expenses']), float(request.form['taxes'])))
        conn.commit()
        flash('Parâmetros financeiros atualizados.', 'success')
        return redirect(url_for('dashboard'))
    adjustments = conn.execute("SELECT extra_expenses, taxes FROM adjustments LIMIT 1").fetchone()
    conn.close()
    return render_template_string(AJUSTES_HTML, adjustments=adjustments)

if __name__ == '__main__':
    init_db()
    print("Iniciando GestorFinance Enterprise (Dark Mode)...")
    print("Acesse no navegador: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)