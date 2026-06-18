import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Page config
st.set_page_config(page_title="Graphing Calculator", layout="wide")
st.title("🧮 Graphing Calculator")

# Sidebar controls
with st.sidebar:
    st.header("Functions")
    
    # Function inputs
    num_functions = st.number_input("Number of functions", min_value=1, max_value=5, value=1)
    
    functions = []
    colors = ['blue', 'red', 'green', 'orange', 'purple']
    
    for i in range(num_functions):
        st.subheader(f"f{i+1}(x)")
        expr = st.text_input(f"Function {i+1}", value=["x**2", "sin(x)", "cos(x)", "x**3", "exp(-x**2)"][i], key=f"func_{i}")
        color = st.color_picker(f"Color {i+1}", colors[i], key=f"color_{i}")
        show = st.checkbox(f"Show f{i+1}(x)", True, key=f"show_{i}")
        functions.append({"expr": expr, "color": color, "show": show})
    
    st.divider()
    
    # Range controls
    st.header("Range")
    xmin = st.number_input("X min", value=-10.0)
    xmax = st.number_input("X max", value=10.0)
    ymin = st.number_input("Y min (optional)", value=None, placeholder="Auto")
    ymax = st.number_input("Y max (optional)", value=None, placeholder="Auto")
    
    # Show derivative option
    show_derivative = st.checkbox("Show derivative (numerical)", False)

# Graph area
st.subheader("📊 Function Graph")

# Generate and plot
if st.button("📈 Graph All", type="primary") or True:
    try:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Setup axes
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='black', linewidth=0.8)
        ax.axvline(x=0, color='black', linewidth=0.8)
        ax.set_xlabel('x')
        ax.set_ylabel('f(x)')
        
        # Generate x values
        x_vals = np.linspace(xmin, xmax, 2000)
        
        # Plot each function
        plotted = False
        for func in functions:
            if not func["show"]:
                continue
                
            expr = func["expr"]
            if not expr.strip():
                continue
                
            # Safe evaluation
            try:
                namespace = {
                    'x': x_vals,
                    'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                    'exp': np.exp, 'log': np.log, 'sqrt': np.sqrt,
                    'abs': np.abs, 'pi': np.pi, 'e': np.e
                }
                y_vals = eval(expr, {"__builtins__": {}}, namespace)
                y_vals = np.where(np.isfinite(y_vals), y_vals, np.nan)
                
                if not np.all(np.isnan(y_vals)):
                    ax.plot(x_vals, y_vals, color=func["color"], 
                           linewidth=2.5, label=f"f(x) = {expr}")
                    plotted = True
                    
                    # Show numerical derivative
                    if show_derivative:
                        deriv_vals = np.gradient(y_vals, x_vals)
                        ax.plot(x_vals, deriv_vals, color=func["color"], 
                               linewidth=1.5, linestyle='--', alpha=0.6,
                               label=f"f'(x) ≈ numerical")
            except:
                st.warning(f"Error evaluating: {expr}")
        
        # Apply Y limits
        if ymin is not None:
            ax.set_ylim(bottom=ymin)
        if ymax is not None:
            ax.set_ylim(top=ymax)
            
        if plotted:
            ax.legend(loc='upper right', fontsize=8)
        else:
            st.warning("No valid functions to plot")
            
        st.pyplot(fig)
        
    except Exception as e:
        st.error(f"Error: {str(e)}")

# Instructions
with st.expander("ℹ️ How to use"):
    st.markdown("""
    **Supported functions:**
    - `x**2` - Power
    - `sin(x)`, `cos(x)`, `tan(x)` - Trig functions
    - `exp(x)` - Exponential
    - `log(x)` - Natural log
    - `sqrt(x)` - Square root
    - `abs(x)` - Absolute value
    - `pi`, `e` - Constants
    
    **Examples:**
    - `x**2 + 2*x + 1`
    - `sin(x) * cos(2*x)`
    - `exp(-x**2)`
    - `abs(sin(x))`
    """)

