import tkinter as tk
from tkinter import scrolledtext, ttk
import ast
import builtins
import keyword

class CodeAnalyzer(ast.NodeVisitor):
    def __init__(self):
        self.errors = []
        self.scope_stack = [set()]
        self.builtins = set(dir(builtins))

    def _is_defined(self, name):
        if name in self.builtins or keyword.iskeyword(name):
            return True
        for scope in reversed(self.scope_stack):
            if name in scope:
                return True
        return False

    def visit_Assign(self, node):
        for target in node.targets:
            self._record_target_names(target)
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        self._record_target_names(node.target)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        self._record_target_names(node.target)
        self.generic_visit(node)

    def visit_Import(self, node):
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name.split('.')[0]
            self.scope_stack[-1].add(name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.scope_stack[-1].add(name)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.scope_stack[-1].add(node.name)
        self.scope_stack.append(set())
        for arg in node.args.args:
            self.scope_stack[-1].add(arg.arg)
        for arg in getattr(node.args, "kwonlyargs", []):
            self.scope_stack[-1].add(arg.arg)
        if node.args.vararg:
            self.scope_stack[-1].add(node.args.vararg.arg)
        if node.args.kwarg:
            self.scope_stack[-1].add(node.args.kwarg.arg)
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_ClassDef(self, node):
        self.scope_stack[-1].add(node.name)
        self.scope_stack.append(set())
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_For(self, node):
        self._record_target_names(node.target)
        self.generic_visit(node)

    def visit_With(self, node):
        for item in node.items:
            if item.optional_vars:
                self._record_target_names(item.optional_vars)
        self.generic_visit(node)

    def visit_ListComp(self, node):
        for gen in node.generators:
            self._record_target_names(gen.target)
        self.generic_visit(node)

    def visit_SetComp(self, node):
        for gen in node.generators:
            self._record_target_names(gen.target)
        self.generic_visit(node)

    def visit_DictComp(self, node):
        for gen in node.generators:
            self._record_target_names(gen.target)
        self.generic_visit(node)

    def visit_GeneratorExp(self, node):
        for gen in node.generators:
            self._record_target_names(gen.target)
        self.generic_visit(node)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            if not self._is_defined(node.id):
                self.errors.append(f"🔴 Line {node.lineno}: Undefined variable '{node.id}'")
        self.generic_visit(node)

    def _record_target_names(self, target):
        if isinstance(target, ast.Name):
            self.scope_stack[-1].add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._record_target_names(elt)
        elif isinstance(target, ast.Attribute):
            pass
        else:
            pass

def analyze_code(code):
    try:
        tree = ast.parse(code)
        analyzer = CodeAnalyzer()
        analyzer.visit(tree)
        compile(code, "<string>", "exec")
        seen = set()
        unique = []
        for e in analyzer.errors:
            if e not in seen:
                unique.append(e)
                seen.add(e)
        return unique if unique else ["✅ Perfect! No static issues found!"]
    except SyntaxError as e:
        return [f"🔴 SyntaxError line {e.lineno}: {e.msg}"]

class DebugBotModern(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🐍 Python DebugBot - Fixed Analyzer")
        self.geometry("1200x800")
        self.minsize(900, 600)
        self.configure(bg="#0d1117")
        try:
            self.attributes('-alpha', 0.99)
        except Exception:
            pass
        self.style = ttk.Style(self)
        self.setup_styles()
        self.create_widgets()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        w = self.winfo_screenwidth()
        h = self.winfo_screenheight()
        x = int((w / 2) - (self.winfo_width() / 2))
        y = int((h / 2) - (self.winfo_height() / 2))
        self.geometry(f"+{x}+{y}")

    def setup_styles(self):
        self.style.theme_use('clam')
        self.style.configure('Dark.TFrame', background='#0d1117')
        self.style.configure('Dark.TLabel', background='#0d1117', foreground='#ffffff')

    def create_widgets(self):
        header = tk.Frame(self, bg='#11141a', height=70)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(header, text="🐍 Python DebugBot AI", font=('Segoe UI', 20, 'bold'),
                 bg='#11141a', fg='#9aa7ff').pack(side='left', padx=20, pady=10)

        main_paned = ttk.PanedWindow(self, orient='horizontal')
        main_paned.pack(fill='both', expand=True, padx=12, pady=12)

        sidebar = tk.Frame(main_paned, bg='#0f1419', width=220)
        sidebar.pack_propagate(False)
        avatar_frame = tk.Frame(sidebar, bg='#1e2432', bd=0)
        avatar_frame.pack(padx=12, pady=18, fill='x')
        tk.Label(avatar_frame, text="🤖", font=('Segoe UI Emoji', 44), bg='#1e2432', fg='#9aa7ff').pack(pady=12)
        tk.Label(sidebar, text="DebugBot AI", font=('Segoe UI', 14, 'bold'), bg='#0f1419', fg='white').pack(pady=(6,0))
        tk.Label(sidebar, text="Ready to analyze", font=('Segoe UI', 10), bg='#0f1419', fg='#a0a0a0').pack(pady=(0,10))

        tk.Button(sidebar, text="🚀 Analyze", command=self.analyze,
                  bg='#667eea', fg='#111111', font=('Segoe UI', 11, 'bold'),
                  relief='flat').pack(fill='x', padx=20, pady=(10,6))
        tk.Button(sidebar, text="🗑️ Clear Chat", command=self.clear_chat,
                  bg='#f6c85f', fg='#111111', font=('Segoe UI', 11, 'bold'),
                  relief='flat').pack(fill='x', padx=20)
        tk.Button(sidebar, text="✂️ Clear Code", command=lambda: self.code_text.delete("1.0", tk.END),
                  bg='#9ad3bc', fg='#111111', font=('Segoe UI', 11), relief='flat').pack(fill='x', padx=20, pady=(10,0))

        main_paned.add(sidebar, weight=0)

        right_container = ttk.PanedWindow(main_paned, orient='horizontal')
        main_paned.add(right_container, weight=1)

        chat_panel = tk.Frame(right_container, bg='#0f1419')
        chat_label = tk.Label(chat_panel, text="💬 Debug Chat", font=('Segoe UI', 14, 'bold'),
                             bg='#0f1419', fg='white')
        chat_label.pack(anchor='w', padx=10, pady=(10,8))

        self.chat_frame = tk.Frame(chat_panel, bg='#0f1419', relief='solid', bd=1)
        self.chat_frame.pack(fill='both', expand=True, padx=10, pady=(0,10))

        self.chat_canvas = tk.Canvas(self.chat_frame, bg='#0f1419', highlightthickness=0)
        self.chat_scrollbar = ttk.Scrollbar(self.chat_frame, orient='vertical', command=self.chat_canvas.yview)
        self.chat_scrollable = tk.Frame(self.chat_canvas, bg='#0f1419')

        self.chat_scrollable.bind("<Configure>", lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.create_window((0,0), window=self.chat_scrollable, anchor='nw')
        self.chat_canvas.configure(yscrollcommand=self.chat_scrollbar.set)
        self.chat_canvas.pack(side='left', fill='both', expand=True)
        self.chat_scrollbar.pack(side='right', fill='y')

        right_container.add(chat_panel, weight=1)

        code_panel = tk.Frame(right_container, bg='#0a0e17')
        code_label = tk.Label(code_panel, text="💻 Python Code", font=('Segoe UI', 14, 'bold'),
                              bg='#0a0e17', fg='white')
        code_label.pack(anchor='w', padx=10, pady=(10,8))

        code_container = tk.Frame(code_panel, bg='#1b1b1f', relief='solid', bd=1)
        code_container.pack(fill='both', expand=True, padx=10, pady=(0,10))

        self.code_text = scrolledtext.ScrolledText(code_container, height=20, bg='#0f1520', fg='#e6eef8',
                                                  font=('Consolas', 12), insertbackground='#9aa7ff',
                                                  relief='flat', bd=0, padx=12, pady=12)
        self.code_text.pack(fill='both', expand=True, padx=6, pady=6)
        self.code_text.bind('<Control-Return>', lambda e: self.analyze())

        btn_frame = tk.Frame(code_panel, bg='#0a0e17')
        btn_frame.pack(fill='x', pady=10)

        analyze_btn = tk.Button(btn_frame, text="🚀 ANALYZE CODE", command=self.analyze,
                               bg='#238636', fg='#111111', font=('Segoe UI', 14, 'bold'),
                               relief='flat', padx=40, pady=12, cursor='hand2')
        analyze_btn.pack(side='left', padx=(0, 15))

        clear_btn = tk.Button(btn_frame, text="🗑 CLEAR CHAT", command=self.clear_chat,
                             bg='#da3633', fg='#111111', font=('Segoe UI', 14, 'bold'),
                             relief='flat', padx=40, pady=12, cursor='hand2')
        clear_btn.pack(side='left')

        right_container.add(code_panel, weight=1)

        self.add_chat_message("👋 Hi! Paste your Python code on the right and press Analyze or Ctrl+Enter!")

    def _find_label_text(self, widget):
        if isinstance(widget, tk.Label):
            try:
                return widget.cget("text")
            except Exception:
                return None
        for child in widget.winfo_children():
            txt = self._find_label_text(child)
            if txt is not None:
                return txt
        return None

    def add_chat_message(self, message, is_bot=True):
        msg_frame = tk.Frame(self.chat_scrollable, bg='#0f1419')
        msg_frame.pack(fill='x', padx=12, pady=8)

        if is_bot:
            bot_container = tk.Frame(msg_frame, bg='#0f1419')
            bot_container.pack(fill='x')
            bot_frame = tk.Frame(bot_container, bg='#10ac84', relief='solid', bd=0)
            bot_frame.pack(side='right', padx=(0, 8), pady=2)
            tk.Label(bot_frame, text=message, bg='#10ac84', fg='white',
                     font=('Segoe UI', 11), padx=12, pady=10, wraplength=520, justify='left').pack()
        else:
            user_container = tk.Frame(msg_frame, bg='#0f1419')
            user_container.pack(fill='x')
            user_frame = tk.Frame(user_container, bg='#667eea', relief='solid', bd=0)
            user_frame.pack(side='left', padx=(8, 0), pady=2)
            tk.Label(user_frame, text=message, bg='#667eea', fg='white',
                     font=('Segoe UI', 11), padx=12, pady=10, wraplength=520, justify='left').pack()

        self.chat_canvas.update_idletasks()
        try:
            self.chat_canvas.yview_moveto(1.0)
        except Exception:
            pass

    def analyze(self):
        code = self.code_text.get("1.0", tk.END).rstrip()
        if not code.strip():
            self.add_chat_message("⚠️ Please enter Python code first!", is_bot=True)
            return
        self.add_chat_message("🔍 Analyzing your code...", is_bot=True)
        self.update_idletasks()

        results = analyze_code(code)
        self.clear_last_analyzing_message()
        self.add_chat_message("🧾 Analysis results:", is_bot=True)
        for r in results:
            self.add_chat_message(r, is_bot=True)

    def clear_last_analyzing_message(self):
        children = self.chat_scrollable.winfo_children()
        for w in reversed(children):
            text = self._find_label_text(w)
            if text and "Analyzing" in text:
                w.destroy()
                return

    def clear_chat(self):
        for widget in self.chat_scrollable.winfo_children():
            widget.destroy()
        self.code_text.delete("1.0", tk.END)
        self.add_chat_message("👋 Chat cleared! Ready for new code.")

if __name__ == "__main__":
    app = DebugBotModern()
    app.mainloop()