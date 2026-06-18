import customtkinter as ctk
from tkinter import colorchooser
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import re

# Try to import diffstep, but handle it gracefully if not installed
try:
    import diffstep
    DIFFSTEP_AVAILABLE = True
except ImportError:
    DIFFSTEP_AVAILABLE = False
    print("Warning: diffstep not installed. Derivative/Integral features disabled.")
    print("Install with: pip install diffstep")

# Set appearance mode
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class GraphingCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Graphing Calculator - Derivatives")
        self.root.geometry("1200x800")
        
        # Store functions
        self.functions = []
        self.colors = ['#1f77b4', '#d62728', '#2ca02c', '#ff7f0e', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f']
        
        # === MAIN CONTAINER ===
        main_frame = ctk.CTkFrame(root)
        main_frame.pack(fill=ctk.BOTH, expand=True, padx=10, pady=10)
        
        # === LEFT SIDE: CONTROLS ===
        controls_frame = ctk.CTkFrame(main_frame, width=400)
        controls_frame.pack(side=ctk.LEFT, fill=ctk.Y, padx=(0, 10))
        controls_frame.pack_propagate(False)
        
        # Title
        title_label = ctk.CTkLabel(controls_frame, text="🧮 GRAPHS", 
                                   font=ctk.CTkFont(size=20, weight="bold"))
        title_label.pack(pady=(10, 15))
        
        # === FUNCTIONS SECTION ===
        func_label = ctk.CTkLabel(controls_frame, text="Functions", 
                                  font=ctk.CTkFont(size=16, weight="bold"))
        func_label.pack(anchor="w", padx=15, pady=(0, 5))
        
        # Scrollable frame for functions
        self.func_scroll = ctk.CTkScrollableFrame(controls_frame, height=180)
        self.func_scroll.pack(fill=ctk.X, padx=10, pady=(0, 10))
        
        # Add function button
        self.add_btn = ctk.CTkButton(controls_frame, text="+ Add Function", 
                                     command=self.add_function_row,
                                     fg_color="#2ca02c", hover_color="#1e7a1e")
        self.add_btn.pack(pady=(0, 10), padx=10, fill=ctk.X)
        
        # === DERIVATIVE SECTION ===
        calc_frame = ctk.CTkFrame(controls_frame)
        calc_frame.pack(fill=ctk.X, padx=10, pady=5)
        
        ctk.CTkLabel(calc_frame, text="Calculus Tools", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        # Dropdown to select which function to analyze
        self.func_selector = ctk.CTkOptionMenu(calc_frame, values=["f1(x)"], 
                                               command=self.update_calculus_display)
        self.func_selector.pack(pady=5, padx=10, fill=ctk.X)
        
        # Buttons for calculus operations
        btn_row = ctk.CTkFrame(calc_frame)
        btn_row.pack(fill=ctk.X, pady=5)
        
        self.deriv_btn = ctk.CTkButton(btn_row, text="d/dx (Derivative)", 
                                       command=self.show_derivative,
                                       fg_color="#1f77b4",
                                       state="normal" if DIFFSTEP_AVAILABLE else "disabled")
        self.deriv_btn.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, 5))
        
        
        
        # Display for derivative/integral results
        self.result_frame = ctk.CTkFrame(calc_frame)
        self.result_frame.pack(fill=ctk.X, pady=5)
        
        if DIFFSTEP_AVAILABLE:
            result_text = "Select a function and click a tool"
        else:
            result_text = "⚠️ diffstep not installed. Install with: pip install diffstep"
            
        self.result_label = ctk.CTkLabel(self.result_frame, text=result_text, 
                                         font=ctk.CTkFont(size=12), wraplength=350)
        self.result_label.pack(pady=10, padx=10)
        
        # === RANGE SECTION ===
        range_frame = ctk.CTkFrame(controls_frame)
        range_frame.pack(fill=ctk.X, padx=10, pady=5)
        
        ctk.CTkLabel(range_frame, text="X Range", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(5, 0))
        
        ctk.CTkLabel(range_frame, text="Min:").grid(row=1, column=0, padx=5, pady=2, sticky="e")
        self.xmin_entry = ctk.CTkEntry(range_frame, width=80)
        self.xmin_entry.grid(row=1, column=1, padx=5, pady=2)
        self.xmin_entry.insert(0, "-10")
        
        ctk.CTkLabel(range_frame, text="Max:").grid(row=2, column=0, padx=5, pady=2, sticky="e")
        self.xmax_entry = ctk.CTkEntry(range_frame, width=80)
        self.xmax_entry.grid(row=2, column=1, padx=5, pady=2)
        self.xmax_entry.insert(0, "10")
        
        ctk.CTkLabel(range_frame, text="Y Range", font=ctk.CTkFont(weight="bold")).grid(row=3, column=0, columnspan=2, pady=(10, 0))
        
        ctk.CTkLabel(range_frame, text="Min:").grid(row=4, column=0, padx=5, pady=2, sticky="e")
        self.ymin_entry = ctk.CTkEntry(range_frame, width=80)
        self.ymin_entry.grid(row=4, column=1, padx=5, pady=2)
        self.ymin_entry.insert(0, "")
        
        ctk.CTkLabel(range_frame, text="Max:").grid(row=5, column=0, padx=5, pady=2, sticky="e")
        self.ymax_entry = ctk.CTkEntry(range_frame, width=80)
        self.ymax_entry.grid(row=5, column=1, padx=5, pady=2)
        self.ymax_entry.insert(0, "")
        
        
        
        # === BUTTONS ===
        btn_frame = ctk.CTkFrame(controls_frame)
        btn_frame.pack(fill=ctk.X, padx=10, pady=10)
        
        self.graph_btn = ctk.CTkButton(btn_frame, text="📈 Graph All", 
                                       command=self.plot_functions,
                                       fg_color="#1f77b4", height=40)
        self.graph_btn.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, 5))
        
        self.clear_btn = ctk.CTkButton(btn_frame, text="🗑️ Clear", 
                                       command=self.clear_graph,
                                       fg_color="#d62728", height=40)
        self.clear_btn.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(5, 0))
        
        # Status
        self.status_label = ctk.CTkLabel(controls_frame, text="Ready", 
                                         font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=10)
        
        # === RIGHT SIDE: GRAPH ===
        graph_frame = ctk.CTkFrame(main_frame)
        graph_frame.pack(side=ctk.RIGHT, fill=ctk.BOTH, expand=True)
        
        # Matplotlib figure
        self.figure = plt.Figure(figsize=(9, 7), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, graph_frame)
        self.canvas.get_tk_widget().pack(fill=ctk.BOTH, expand=True, padx=5, pady=5)
        
        # Initial setup
        self.setup_axes()
        self.add_function_row()
        
        # Keyboard shortcut
        self.root.bind('<Return>', lambda event: self.plot_functions())
        
    def setup_axes(self):
        """Setup the graph axes and grid"""
        self.ax.clear()
        self.ax.grid(True, alpha=0.3)
        self.ax.axhline(y=0, color='black', linewidth=0.8)
        self.ax.axvline(x=0, color='black', linewidth=0.8)
        self.ax.set_xlabel('x', fontsize=10)
        self.ax.set_ylabel('f(x)', fontsize=10)
        self.ax.set_title('Function Graphs', fontsize=12, fontweight='bold')
        
    def add_function_row(self):
        """Add a new function input row"""
        row_num = len(self.functions)
        color = self.colors[row_num % len(self.colors)]
        
        # Create frame for this function
        func_row = ctk.CTkFrame(self.func_scroll)
        func_row.pack(fill=ctk.X, pady=3)
        
        # Function entry
        ctk.CTkLabel(func_row, text=f"f{row_num+1}(x) =", width=50).pack(side=ctk.LEFT, padx=(5, 2))
        expr_entry = ctk.CTkEntry(func_row, width=120)
        expr_entry.pack(side=ctk.LEFT, padx=2, fill=ctk.X, expand=True)
        
        # Default examples
        examples = ["x**2", "sin(x)", "cos(x)", "x**3 - 3*x", "exp(-x**2)", "tan(x)"]
        if row_num < len(examples):
            expr_entry.insert(0, examples[row_num])
        
        # Color picker
        color_btn = ctk.CTkButton(func_row, text="●", width=30, 
                                 fg_color=color, hover_color=color)
        color_btn.pack(side=ctk.LEFT, padx=2)
        
        # Visibility checkbox
        visible_var = ctk.BooleanVar(value=True)
        visible_cb = ctk.CTkCheckBox(func_row, text="", variable=visible_var, width=20)
        visible_cb.pack(side=ctk.LEFT, padx=2)
        
        # Remove button
        remove_btn = ctk.CTkButton(func_row, text="✕", width=30,
                                  fg_color="transparent", hover_color="#d62728")
        remove_btn.pack(side=ctk.LEFT, padx=2)
        
        # Store function data
        func_data = {
            "frame": func_row,
            "entry": expr_entry,
            "color": color,
            "color_btn": color_btn,
            "visible": visible_var,
            "remove_btn": remove_btn,
            "derivative": None,
            "integral": None
        }
        
        # Bind events
        color_btn.configure(command=lambda f=func_data: self.choose_color(f))
        remove_btn.configure(command=lambda f=func_data: self.remove_function(f))
        expr_entry.bind('<KeyRelease>', lambda e, f=func_data: self.on_function_change(f))
        
        self.functions.append(func_data)
        
        # Update function selector dropdown
        self.update_function_selector()
        
    def on_function_change(self, func_data):
        """Called when a function expression changes"""
        func_data["derivative"] = None
        func_data["integral"] = None
        
    def update_function_selector(self):
        """Update the dropdown with current function names"""
        values = [f"f{i+1}(x)" for i in range(len(self.functions))]
        if values:
            self.func_selector.configure(values=values)
            if not self.func_selector.get() or self.func_selector.get() not in values:
                self.func_selector.set(values[0])
                
    def update_calculus_display(self, *args):
        """Update the calculus display when selector changes"""
        self.result_label.configure(text="Select a function and click a tool")
        
    def get_selected_function(self):
        """Get the currently selected function data"""
        selected = self.func_selector.get()
        if not selected:
            return None
        match = re.search(r'\d+', selected)
        if match:
            idx = int(match.group()) - 1
            if idx < len(self.functions):
                return self.functions[idx]
        return None
        
    def convert_to_diffstep_format(self, expr):
        """Convert Python expression to diffstep-compatible format"""
        try:
            # diffstep uses ^ for power, not **
            expr = expr.replace('**', '^')
            # diffstep uses 'e' not 'exp' for exponential
            expr = expr.replace('exp', 'e')
            return expr
        except:
            return expr
        
    def show_derivative(self):
        """Compute and display the derivative of the selected function"""
        if not DIFFSTEP_AVAILABLE:
            self.result_label.configure(text="⚠️ diffstep not installed. Install with: pip install diffstep", 
                                       text_color="#d62728")
            return
            
        func_data = self.get_selected_function()
        if not func_data:
            self.result_label.configure(text="No function selected", text_color="#d62728")
            return
            
        expr = func_data["entry"].get()
        if not expr.strip():
            self.result_label.configure(text="Function is empty", text_color="#d62728")
            return
            
        try:
            # Convert to diffstep format
            expr_diff = self.convert_to_diffstep_format(expr)
            
            # Compute derivative
            derivative = diffstep.diffstep(expr_diff)
            
            # Store derivative
            func_data["derivative"] = derivative
            
            # Display result
            self.result_label.configure(
                text=f"f'(x) = {derivative}\n\nOriginal: f(x) = {expr}",
                text_color="#1f77b4"
            )
            
            # Auto-graph if checkbox is checked
            if self.show_deriv_check.get():
                self.plot_functions()
                
            self.status_label.configure(text=f"Derivative computed: f'(x) = {derivative}", 
                                       text_color="#1f77b4")
                                       
        except Exception as e:
            self.result_label.configure(text=f"Error computing derivative: {str(e)}", 
                                       text_color="#d62728")
            self.status_label.configure(text="Derivative error", text_color="#d62728")
            
    def show_integral(self):
        """Compute and display the integral of the selected function"""
        if not DIFFSTEP_AVAILABLE:
            self.result_label.configure(text="⚠️ diffstep not installed. Install with: pip install diffstep", 
                                       text_color="#d62728")
            return
            
        func_data = self.get_selected_function()
        if not func_data:
            self.result_label.configure(text="No function selected", text_color="#d62728")
            return
            
        expr = func_data["entry"].get()
        if not expr.strip():
            self.result_label.configure(text="Function is empty", text_color="#d62728")
            return
            
        try:
            # Convert to diffstep format
            expr_int = self.convert_to_diffstep_format(expr)
            
            # Compute integral
            integral = diffstep.integrate(expr_int)
            
            # Store integral
            func_data["integral"] = integral
            
            # Display result
            self.result_label.configure(
                text=f"∫ f(x) dx = {integral} + C\n\nOriginal: f(x) = {expr}",
                text_color="#ff7f0e"
            )
            
            self.status_label.configure(text=f"Integral computed: ∫ f(x) dx = {integral} + C", 
                                       text_color="#ff7f0e")
                                       
        except Exception as e:
            self.result_label.configure(text=f"Error computing integral: {str(e)}", 
                                       text_color="#d62728")
            self.status_label.configure(text="Integral error", text_color="#d62728")
        
    def choose_color(self, func_data):
        """Open color picker for a function"""
        color_code = colorchooser.askcolor(title="Choose color", color=func_data["color"])
        if color_code and color_code[1]:
            func_data["color"] = color_code[1]
            func_data["color_btn"].configure(fg_color=color_code[1], hover_color=color_code[1])
            
    def remove_function(self, func_data):
        """Remove a function row"""
        if len(self.functions) > 1:
            func_data["frame"].destroy()
            self.functions.remove(func_data)
            self.update_function_selector()
            self.status_label.configure(text="Function removed", text_color="#ff7f0e")
            self.plot_functions()
        else:
            self.status_label.configure(text="Keep at least one function", text_color="#d62728")
            
    def safe_eval_function(self, expr, x_vals):
        """Safely evaluate a function expression with trig and numpy support"""
        try:
            # Handle diffstep format if necessary
            if '^' in expr:
                expr = expr.replace('^', '**')
            
            namespace = {
                'x': x_vals,
                'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                'arcsin': np.arcsin, 'arccos': np.arccos, 'arctan': np.arctan,
                'sinh': np.sinh, 'cosh': np.cosh, 'tanh': np.tanh,
                'exp': np.exp, 'log': np.log, 'log10': np.log10,
                'sqrt': np.sqrt, 'abs': np.abs, 'pi': np.pi, 'e': np.e,
                'degrees': np.degrees, 'radians': np.radians
            }
            result = eval(expr, {"__builtins__": {}}, namespace)
            
            if isinstance(result, (int, float)):
                result = np.full_like(x_vals, result, dtype=float)
            
            result = np.where(np.isfinite(result), result, np.nan)
            return result
        except Exception as e:
            return None
            
    def plot_functions(self):
        """Plot all visible functions with optional derivative overlay"""
        try:
            # Get X range
            xmin = float(self.xmin_entry.get())
            xmax = float(self.xmax_entry.get())
            
            if xmin >= xmax:
                self.status_label.configure(text="Error: x min must be less than x max", text_color="#d62728")
                return
                
            # Get Y range
            ymin_str = self.ymin_entry.get().strip()
            ymax_str = self.ymax_entry.get().strip()
            
            ymin = None
            ymax = None
            
            if ymin_str:
                ymin = float(ymin_str)
            if ymax_str:
                ymax = float(ymax_str)
                
            if ymin is not None and ymax is not None and ymin >= ymax:
                self.status_label.configure(text="Error: y min must be less than y max", text_color="#d62728")
                return
                
            # Generate x values
            x_vals = np.linspace(xmin, xmax, 2000)
            
            # Setup axes
            self.setup_axes()
            
            if ymin is not None or ymax is not None:
                self.ax.set_ylim(ymin, ymax)
            
            # Plot each visible function
            plotted_count = 0
            for func_data in self.functions:
                if not func_data["visible"].get():
                    continue
                    
                expr = func_data["entry"].get()
                if not expr.strip():
                    continue
                    
                y_vals = self.safe_eval_function(expr, x_vals)
                
                if y_vals is not None:
                    if not np.all(np.isnan(y_vals)):
                        self.ax.plot(x_vals, y_vals, color=func_data["color"], 
                                   linewidth=2.5, label=f"f(x) = {expr}")
                        plotted_count += 1
                        
                        # Plot derivative if available and checkbox is checked
                        if DIFFSTEP_AVAILABLE and self.show_deriv_check.get() and func_data["derivative"]:
                            deriv_expr = func_data["derivative"]
                            # Convert diffstep format back to Python
                            deriv_python = deriv_expr.replace('^', '**')
                            try:
                                deriv_vals = self.safe_eval_function(deriv_python, x_vals)
                                if deriv_vals is not None and not np.all(np.isnan(deriv_vals)):
                                    self.ax.plot(x_vals, deriv_vals, 
                                               color=func_data["color"], 
                                               linewidth=1.5, linestyle='--',
                                               alpha=0.7,
                                               label=f"f'(x) = {deriv_expr}")
                            except:
                                pass
                    else:
                        self.status_label.configure(text=f"Warning: '{expr}' produced no valid points", text_color="#ff7f0e")
                else:
                    self.status_label.configure(text=f"Error evaluating: {expr}", text_color="#d62728")
            
            if plotted_count == 0:
                self.status_label.configure(text="No valid functions to plot", text_color="#d62728")
            else:
                self.status_label.configure(text=f"✅ Plotted {plotted_count} function(s)", text_color="#2ca02c")
            
            if plotted_count > 0:
                self.ax.legend(loc='upper right', fontsize=8)
            self.canvas.draw()
            
        except ValueError as e:
            self.status_label.configure(text=f"Invalid input: {str(e)}", text_color="#d62728")
        except Exception as e:
            self.status_label.configure(text=f"Error: {str(e)}", text_color="#d62728")
            
    def clear_graph(self):
        """Clear the graph"""
        self.setup_axes()
        self.canvas.draw()
        self.status_label.configure(text="Graph cleared", text_color="gray")

# Run the app
if __name__ == "__main__":
    root = ctk.CTk()
    app = GraphingCalculator(root)
    root.mainloop()
