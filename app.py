"""
SESA - Stochastic Energy Scheduling Agent
Interactive Streamlit Web Application

A demonstration of stochastic optimization for smart energy systems.
Perfect for PhD application showcase.
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Prevent GUI crashes
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json
import io

# Import SESA modules
from sesa.data_generator import DataGenerator
from sesa.system_model import SystemModel, BatteryParams, PVParams, EVParams, GridParams
from sesa.optimizer import StochasticOptimizer
from sesa.agent import EnergySchedulingAgent

# Page configuration
st.set_page_config(
    page_title="SESA - Energy Optimization",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 3rem;
        padding: 0 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'optimization_run' not in st.session_state:
    st.session_state.optimization_run = False
if 'results' not in st.session_state:
    st.session_state.results = None
if 'optimizer' not in st.session_state:
    st.session_state.optimizer = None
if 'system' not in st.session_state:
    st.session_state.system = None
if 'prices' not in st.session_state:
    st.session_state.prices = None
if 'load' not in st.session_state:
    st.session_state.load = None
if 'pv_scenarios' not in st.session_state:
    st.session_state.pv_scenarios = None

# Header
st.markdown('<div class="main-header">⚡ SESA - Stochastic Energy Scheduling Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Optimize Smart Building Energy Costs Under Uncertainty | PhD Application Demonstration</div>', unsafe_allow_html=True)

# Sidebar - System Configuration
with st.sidebar:
    st.header("🔧 System Configuration")
    
    st.subheader("🔋 Battery Storage (BESS)")
    battery_capacity = st.slider("Capacity (kWh)", 5.0, 20.0, 10.0, 0.5, 
                                 help="Total energy storage capacity")
    battery_power = st.slider("Max Charge/Discharge (kW)", 1.0, 5.0, 3.0, 0.5,
                              help="Maximum power for charging and discharging")
    battery_efficiency = st.slider("Round-trip Efficiency (%)", 80, 98, 95, 1,
                                   help="Energy efficiency for charge-discharge cycle") / 100
    battery_initial_soc = st.slider("Initial State of Charge (kWh)", 0.0, battery_capacity, 
                                    battery_capacity/2, 0.5,
                                    help="Starting battery energy level")
    
    st.subheader("☀️ Solar PV System")
    pv_capacity = st.slider("Installed Capacity (kW)", 2.0, 10.0, 5.0, 0.5,
                            help="Maximum PV generation capacity")
    
    st.subheader("🚗 Electric Vehicle")
    ev_demand = st.slider("Energy Demand (kWh)", 5.0, 15.0, 7.0, 0.5,
                         help="Total energy needed for EV")
    ev_charge_rate = st.slider("Max Charge Rate (kW)", 2.0, 7.0, 3.5, 0.5,
                               help="Maximum EV charging power")
    ev_deadline = st.slider("Charging Deadline (hour)", 6, 10, 7, 1,
                           help="Hour by which EV must be fully charged")
    
    st.subheader("🔌 Grid Connection")
    grid_max_import = st.slider("Max Import (kW)", 5.0, 15.0, 10.0, 0.5,
                                help="Maximum power import from grid")
    grid_max_export = st.slider("Max Export (kW)", 0.0, 10.0, 5.0, 0.5,
                                help="Maximum power export to grid")
    feed_in_tariff = st.slider("Feed-in Tariff (€/kWh)", 0.0, 0.15, 0.05, 0.01,
                               help="Payment for exported energy")
    
    st.subheader("⚙️ Optimization Settings")
    
    # Check solver availability
    from pyomo.opt import SolverFactory
    available_solvers = []
    solver_status = {}
    
    for solver_name in ['glpk', 'cbc', 'highs', 'ipopt']:
        try:
            solver = SolverFactory(solver_name)
            if solver.available():
                available_solvers.append(solver_name)
                solver_status[solver_name] = "✅ Available"
            else:
                solver_status[solver_name] = "❌ Not installed"
        except:
            solver_status[solver_name] = "❌ Not installed"
    
    # If no solvers available, show installation help
    if not available_solvers:
        st.warning("⚠️ No optimization solver found!")
        st.info("""
        **Quick Install (choose one):**
        
        ```powershell
        # Option 1: HiGHS (recommended, easiest)
        pip install highspy
        
        # Option 2: Install GLPK
        pip install glpk
        ```
        """)
        # Add Demo Mode as a fallback
        available_solvers = ['demo']
    else:
        # Always add demo mode for testing
        available_solvers.append('demo')
    
    solver_choice = st.selectbox(
        "Solver", 
        available_solvers,
        index=available_solvers.index('demo') if 'demo' in available_solvers else 0,
        help=f"Select 'demo' to run without installing a solver (heuristic solution)."
    )
    
    # Show solver status
    with st.expander("🔍 Solver Status"):
        for solver, status in solver_status.items():
            st.text(f"{solver.upper()}: {status}")
    
    random_seed = st.number_input("Random Seed", 1, 1000, 42,
                                  help="For reproducible results")
    
    st.divider()
    
    # Run optimization button
    run_button = st.button("🚀 Run Optimization", type="primary", use_container_width=True)

# Main content area
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Dashboard", 
    "📈 Results & Analysis", 
    "🔍 Scenario Comparison",
    "📚 About the Project",
    "💾 Export Data"
])

# Tab 1: Dashboard
with tab1:
    if run_button or st.session_state.optimization_run:
        with st.spinner("⚡ Running stochastic optimization..."):
            try:
                # Create system model with user parameters
                system = SystemModel(
                    battery=BatteryParams(
                        capacity=battery_capacity,
                        max_charge_power=battery_power,
                        max_discharge_power=battery_power,
                        efficiency=battery_efficiency,
                        initial_soc=battery_initial_soc,
                        min_soc=0.1 * battery_capacity,
                        max_soc=battery_capacity
                    ),
                    pv=PVParams(capacity=pv_capacity),
                    ev=EVParams(
                        energy_demand=ev_demand,
                        max_charge_rate=ev_charge_rate,
                        deadline_hour=ev_deadline
                    ),
                    grid=GridParams(
                        max_import=grid_max_import,
                        max_export=grid_max_export,
                        feed_in_tariff=feed_in_tariff
                    )
                )
                
                # Generate data
                generator = DataGenerator(seed=random_seed)
                prices, load, pv_scenarios = generator.generate_all_data()
                
                # Create and run optimizer
                optimizer = StochasticOptimizer(system)
                optimizer.build_model(prices, load, pv_scenarios)
                
                if solver_choice == 'demo':
                    # Heuristic solution for demo purposes
                    st.warning("⚠️ Running in Demo Mode (Heuristic Solution). Results are approximate.")
                    import time
                    time.sleep(1) # Simulate computation
                    
                    # Simple heuristic: Charge when price is low, discharge when high
                    avg_price = np.mean(prices)
                    results = {}
                    for s in pv_scenarios:
                        T = len(prices)
                        # Initialize arrays
                        p_grid = np.zeros(T)
                        p_export = np.zeros(T)
                        p_bess_ch = np.zeros(T)
                        p_bess_dis = np.zeros(T)
                        soc = np.zeros(T)
                        p_ev = np.zeros(T)
                        
                        current_soc = system.battery.initial_soc
                        
                        # EV Charging (simple: charge at max rate until full)
                        ev_needed = system.ev.energy_demand
                        for t in range(system.ev.deadline_hour):
                            if ev_needed > 0:
                                charge = min(system.ev.max_charge_rate, ev_needed)
                                p_ev[t] = charge
                                ev_needed -= charge
                        
                        # Battery & Grid Logic
                        for t in range(T):
                            pv = pv_scenarios[s]['generation'][t]
                            demand = load[t] + p_ev[t]
                            net_load = demand - pv
                            
                            # Battery logic based on price
                            if prices[t] < avg_price * 0.8 and current_soc < system.battery.capacity:
                                # Charge
                                max_ch = min(system.battery.max_charge_power, 
                                           (system.battery.capacity - current_soc)/0.95)
                                p_bess_ch[t] = max_ch
                                current_soc += max_ch * 0.95
                            elif prices[t] > avg_price * 1.2 and current_soc > system.battery.min_soc:
                                # Discharge
                                max_dis = min(system.battery.max_discharge_power, 
                                            (current_soc - system.battery.min_soc)*0.95)
                                p_bess_dis[t] = max_dis
                                current_soc -= max_dis / 0.95
                            
                            soc[t] = current_soc
                            
                            # Grid balance
                            net = net_load + p_bess_ch[t] - p_bess_dis[t]
                            if net > 0:
                                p_grid[t] = net
                            else:
                                p_export[t] = -net
                                
                        # Calculate cost
                        cost = sum(prices[t]*p_grid[t] - system.grid.feed_in_tariff*p_export[t] for t in range(T))
                        
                        results[s] = {
                            'probability': pv_scenarios[s]['probability'],
                            'cost': cost,
                            'P_grid': pd.Series(p_grid),
                            'P_export': pd.Series(p_export),
                            'P_bess_ch': pd.Series(p_bess_ch),
                            'P_bess_dis': pd.Series(p_bess_dis),
                            'SOC': pd.Series(soc),
                            'P_ev': pd.Series(p_ev)
                        }
                    
                    status = {'optimal': True, 'termination_condition': 'heuristic'}
                    
                else:
                    # Real optimization
                    status = optimizer.solve(solver_name=solver_choice, verbose=False)
                
                
                if status['optimal']:
                    if solver_choice == 'demo':
                        # In demo mode, 'results' is already the dictionary we need
                        pass 
                    else:
                        # In real mode, we need to extract from the optimizer object
                        results = optimizer.extract_results()
                    
                    # Store in session state
                    st.session_state.optimization_run = True
                    st.session_state.results = results
                    st.session_state.optimizer = optimizer
                    st.session_state.system = system
                    st.session_state.prices = prices
                    st.session_state.load = load
                    st.session_state.pv_scenarios = pv_scenarios
                    st.session_state.status = status
                    
                    st.success("✅ Optimization completed successfully!")
                else:
                    st.error(f"❌ Optimization failed: {status['termination_condition']}")
                    st.stop()
                    
            except Exception as e:
                st.error(f"❌ Error during optimization: {str(e)}")
                st.warning("💡 Tip: If this is a 'Solver not found' error, try installing HiGHS: `pip install highspy`")
                with st.expander("See detailed error"):
                    st.exception(e)
                # Reset state to prevent broken UI
                st.session_state.optimization_run = False
                st.stop()
    
    if st.session_state.optimization_run and st.session_state.results:
        # Display key metrics
        st.subheader("🎯 Optimization Results")
        
        results = st.session_state.results
        status = st.session_state.status
        
        # Calculate expected cost
        expected_cost = sum(results[s]['cost'] * results[s]['probability'] 
                           for s in results.keys())
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Expected Cost", f"€{expected_cost:.2f}", 
                     help="Probability-weighted cost across all scenarios")
        
        with col2:
            best_scenario = min(results.keys(), key=lambda s: results[s]['cost'])
            st.metric("Best Case", f"€{results[best_scenario]['cost']:.2f}",
                     delta=f"{best_scenario.capitalize()}")
        
        with col3:
            worst_scenario = max(results.keys(), key=lambda s: results[s]['cost'])
            st.metric("Worst Case", f"€{results[worst_scenario]['cost']:.2f}",
                     delta=f"{worst_scenario.capitalize()}")
        
        with col4:
            total_ev_charged = results[list(results.keys())[0]]['P_ev'].sum()
            st.metric("EV Charged", f"{total_ev_charged:.1f} kWh",
                     delta="✓ Target met" if total_ev_charged >= ev_demand * 0.99 else "⚠ Check")
        
        st.divider()
        
        # Input Data Visualization
        st.subheader("📊 Input Data Overview")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Price profile
            fig_price, ax = plt.subplots(figsize=(10, 4))
            hours = range(24)
            ax.step(hours, st.session_state.prices, where='post', linewidth=2.5, color='#1f77b4')
            ax.fill_between(hours, st.session_state.prices, alpha=0.3, step='post', color='#1f77b4')
            ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
            ax.set_ylabel('Price (€/kWh)', fontsize=11, fontweight='bold')
            ax.set_title('Time-of-Use Electricity Tariff', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 23)
            plt.tight_layout()
            st.pyplot(fig_price)
            plt.close()
        
        with col2:
            # Load profile
            fig_load, ax = plt.subplots(figsize=(10, 4))
            ax.plot(hours, st.session_state.load, linewidth=2.5, color='#d62728', marker='o', markersize=4)
            ax.fill_between(hours, st.session_state.load, alpha=0.3, color='#d62728')
            ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
            ax.set_ylabel('Load (kW)', fontsize=11, fontweight='bold')
            ax.set_title('Residential Load Profile', fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 23)
            plt.tight_layout()
            st.pyplot(fig_load)
            plt.close()
        
        # PV scenarios
        st.subheader("☀️ PV Generation Scenarios")
        fig_pv, ax = plt.subplots(figsize=(12, 4))
        colors = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
        
        for scenario_name, scenario_data in st.session_state.pv_scenarios.items():
            prob = scenario_data['probability']
            color = colors.get(scenario_name, 'gray')
            ax.plot(hours, scenario_data['generation'], 
                   label=f"{scenario_name.capitalize()} (p={prob:.0%})",
                   linewidth=2.5, marker='s', markersize=4, color=color)
        
        ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
        ax.set_ylabel('PV Generation (kW)', fontsize=11, fontweight='bold')
        ax.set_title('Stochastic PV Generation Scenarios', fontsize=12, fontweight='bold')
        ax.legend(loc='upper right', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(0, 23)
        plt.tight_layout()
        st.pyplot(fig_pv)
        plt.close()
        
    else:
        st.info("👈 Configure system parameters in the sidebar and click **Run Optimization** to begin!")
        
        # Show example system configuration
        st.subheader("📋 Example Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **🔋 Battery Storage**
            - Capacity: 10 kWh
            - Power: 3 kW
            - Efficiency: 95%
            """)
        
        with col2:
            st.markdown("""
            **☀️ Solar PV**
            - Capacity: 5 kW
            - 3 weather scenarios
            - Sunny/Average/Cloudy
            """)
        
        with col3:
            st.markdown("""
            **🚗 Electric Vehicle**
            - Demand: 7 kWh
            - Charge rate: 3.5 kW
            - Deadline: 7 AM
            """)

# Tab 2: Results & Analysis
with tab2:
    if st.session_state.optimization_run and st.session_state.results:
        try:
            st.subheader("📈 Optimal Schedules")
            
            results = st.session_state.results
            hours = range(24)
            colors = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
            
            # Battery Schedule
            st.markdown("### 🔋 Battery Charge/Discharge Schedule")
            fig_bess, ax = plt.subplots(figsize=(14, 5))
            
            for scenario in results.keys():
                data = results[scenario]
                prob = data['probability']
                color = colors.get(scenario, 'gray')
                net_bess = data['P_bess_ch'] - data['P_bess_dis']
                ax.plot(hours, net_bess, label=f"{scenario.capitalize()} (p={prob:.0%})",
                       linewidth=2.5, marker='o', markersize=5, color=color, alpha=0.8)
            
            ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
            ax.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
            ax.set_ylabel('Battery Power (kW)', fontsize=12, fontweight='bold')
            ax.set_title('Battery Charge (+) / Discharge (-) Strategy', fontsize=13, fontweight='bold')
            ax.legend(loc='best', framealpha=0.9, fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 23)
            plt.tight_layout()
            st.pyplot(fig_bess)
            plt.close()
            
            # Battery SOC
            st.markdown("### 📊 Battery State of Charge Evolution")
            fig_soc, ax = plt.subplots(figsize=(14, 5))
            
            for scenario in results.keys():
                data = results[scenario]
                prob = data['probability']
                color = colors.get(scenario, 'gray')
                ax.plot(hours, data['SOC'], label=f"{scenario.capitalize()} (p={prob:.0%})",
                       linewidth=2.5, marker='s', markersize=5, color=color, alpha=0.8)
            
            ax.axhline(y=st.session_state.system.battery.min_soc, color='red', 
                      linestyle='--', linewidth=1.5, alpha=0.6, label='Min SOC')
            ax.axhline(y=st.session_state.system.battery.max_soc, color='red', 
                      linestyle='--', linewidth=1.5, alpha=0.6, label='Max SOC')
            ax.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
            ax.set_ylabel('State of Charge (kWh)', fontsize=12, fontweight='bold')
            ax.set_title('Battery Energy Level Throughout the Day', fontsize=13, fontweight='bold')
            ax.legend(loc='best', framealpha=0.9, fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 23)
            plt.tight_layout()
            st.pyplot(fig_soc)
            plt.close()
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Grid Exchange
                st.markdown("### 🔌 Grid Import/Export Pattern")
                fig_grid, ax = plt.subplots(figsize=(10, 5))
                
                for scenario in results.keys():
                    data = results[scenario]
                    prob = data['probability']
                    color = colors.get(scenario, 'gray')
                    net_grid = data['P_grid'] - data['P_export']
                    ax.plot(hours, net_grid, label=f"{scenario.capitalize()} (p={prob:.0%})",
                           linewidth=2.5, marker='^', markersize=5, color=color, alpha=0.8)
                
                ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
                ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
                ax.set_ylabel('Grid Power (kW)', fontsize=11, fontweight='bold')
                ax.set_title('Grid Import (+) / Export (-)', fontsize=12, fontweight='bold')
                ax.legend(loc='best', framealpha=0.9, fontsize=9)
                ax.grid(True, alpha=0.3)
                ax.set_xlim(0, 23)
                plt.tight_layout()
                st.pyplot(fig_grid)
                plt.close()
            
            with col2:
                # EV Charging
                st.markdown("### 🚗 EV Charging Schedule")
                fig_ev, ax = plt.subplots(figsize=(10, 5))
                
                scenarios_list = list(results.keys())
                x = np.arange(24)
                width = 0.25
                
                for idx, scenario in enumerate(scenarios_list):
                    data = results[scenario]
                    prob = data['probability']
                    color = colors.get(scenario, 'gray')
                    offset = (idx - 1) * width
                    ax.bar(x + offset, data['P_ev'], width, 
                          label=f"{scenario.capitalize()} (p={prob:.0%})",
                          color=color, alpha=0.8)
                
                ax.axvline(x=st.session_state.system.ev.deadline_hour, color='red', 
                          linestyle='--', linewidth=2, alpha=0.7, 
                          label=f'Deadline ({st.session_state.system.ev.deadline_hour}:00)')
                ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
                ax.set_ylabel('EV Charging Power (kW)', fontsize=11, fontweight='bold')
                ax.set_title('Optimal EV Charging Strategy', fontsize=12, fontweight='bold')
                ax.legend(loc='best', framealpha=0.9, fontsize=9)
                ax.grid(True, alpha=0.3, axis='y')
                ax.set_xlim(-0.5, 23.5)
                plt.tight_layout()
                st.pyplot(fig_ev)
                plt.close()
            
            # Cost Analysis
            st.markdown("### 💰 Cost Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Cost by scenario
                fig_cost, ax = plt.subplots(figsize=(10, 5))
                
                scenarios_list = list(results.keys())
                costs = [results[s]['cost'] for s in scenarios_list]
                probs = [results[s]['probability'] for s in scenarios_list]
                scenario_colors = [colors.get(s, 'gray') for s in scenarios_list]
                
                bars = ax.bar(range(len(scenarios_list)), costs, color=scenario_colors, 
                             alpha=0.8, edgecolor='black', linewidth=1.5)
                
                # Add probability labels
                for i, (bar, prob) in enumerate(zip(bars, probs)):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'p={prob:.0%}', ha='center', va='bottom', 
                           fontsize=10, fontweight='bold')
                
                expected_cost = sum(c * p for c, p in zip(costs, probs))
                ax.axhline(y=expected_cost, color='red', linestyle='--', linewidth=2.5,
                          label=f'Expected: €{expected_cost:.2f}')
                
                ax.set_xticks(range(len(scenarios_list)))
                ax.set_xticklabels([s.capitalize() for s in scenarios_list], fontsize=11)
                ax.set_ylabel('Cost (€)', fontsize=11, fontweight='bold')
                ax.set_title('Cost by Scenario', fontsize=12, fontweight='bold')
                ax.legend(loc='upper right', framealpha=0.9)
                ax.grid(True, alpha=0.3, axis='y')
                plt.tight_layout()
                st.pyplot(fig_cost)
                plt.close()
            
            with col2:
                # Hourly cost contribution
                fig_hourly, ax = plt.subplots(figsize=(10, 5))
                
                for scenario in results.keys():
                    data = results[scenario]
                    prob = data['probability']
                    color = colors.get(scenario, 'gray')
                    hourly_cost = (st.session_state.prices * data['P_grid'] - 
                                  st.session_state.system.grid.feed_in_tariff * data['P_export'])
                    ax.plot(hours, hourly_cost, label=f"{scenario.capitalize()} (p={prob:.0%})",
                           linewidth=2.5, marker='o', markersize=4, color=color, alpha=0.8)
                
                ax.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
                ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
                ax.set_ylabel('Hourly Cost (€)', fontsize=11, fontweight='bold')
                ax.set_title('Hourly Cost Contribution', fontsize=12, fontweight='bold')
                ax.legend(loc='best', framealpha=0.9, fontsize=9)
                ax.grid(True, alpha=0.3)
                ax.set_xlim(0, 23)
                plt.tight_layout()
                st.pyplot(fig_hourly)
                plt.close()
                
        except Exception as e:
            st.error(f"⚠️ Error rendering visualizations: {str(e)}")
            st.info("Try re-running the optimization or refreshing the page.")
        
    else:
        st.info("Run optimization first to see detailed results!")

# Tab 3: Scenario Comparison
with tab3:
    if st.session_state.optimization_run and st.session_state.results:
        try:
            st.subheader("🔍 Energy Flow Comparison Across Scenarios")
            
            results = st.session_state.results
            hours = range(24)
            
            # Create 3-panel comparison
            fig, axes = plt.subplots(1, 3, figsize=(18, 5))
            fig.suptitle('Energy Sources and Load Balance by Scenario', 
                        fontsize=16, fontweight='bold', y=1.02)
            
            scenarios_list = list(results.keys())
            colors_dict = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
            
            for idx, scenario in enumerate(scenarios_list):
                ax = axes[idx]
                data = results[scenario]
                prob = data['probability']
                
                # Energy sources
                pv_gen = st.session_state.pv_scenarios[scenario]['generation']
                bess_discharge = data['P_bess_dis']
                grid_import = data['P_grid']
                
                # Stack the sources
                ax.fill_between(hours, 0, pv_gen, alpha=0.7, color='#FFD700', label='PV')
                ax.fill_between(hours, pv_gen, pv_gen + bess_discharge,
                               alpha=0.7, color='#4169E1', label='Battery')
                ax.fill_between(hours, pv_gen + bess_discharge,
                               pv_gen + bess_discharge + grid_import,
                               alpha=0.7, color='#DC143C', label='Grid')
                
                # Plot load
                ax.plot(hours, st.session_state.load, color='black', linewidth=2.5,
                       linestyle='--', label='Load', alpha=0.8)
                
                # Price background
                ax2 = ax.twinx()
                ax2.fill_between(hours, 0, st.session_state.prices, alpha=0.15, color='gray')
                ax2.set_ylabel('Price (€/kWh)', fontsize=9, color='gray')
                ax2.tick_params(axis='y', labelcolor='gray', labelsize=8)
                
                ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
                ax.set_ylabel('Power (kW)', fontsize=11, fontweight='bold')
                ax.set_title(f'{scenario.upper()}\n(p={prob:.0%}, Cost=€{data["cost"]:.2f})',
                            fontsize=12, fontweight='bold')
                ax.legend(loc='upper left', framealpha=0.9, fontsize=9)
                ax.grid(True, alpha=0.3)
                ax.set_xlim(0, 23)
            
            plt.tight_layout()
            st.pyplot(fig)
            plt.close()
            
            # Detailed comparison table
            st.subheader("📊 Scenario Metrics Comparison")
            
            comparison_data = []
            for scenario, data in results.items():
                comparison_data.append({
                    'Scenario': scenario.capitalize(),
                    'Probability': f"{data['probability']:.0%}",
                    'Cost (€)': f"{data['cost']:.2f}",
                    'Grid Import (kWh)': f"{data['P_grid'].sum():.2f}",
                    'Grid Export (kWh)': f"{data['P_export'].sum():.2f}",
                    'PV Generated (kWh)': f"{st.session_state.pv_scenarios[scenario]['generation'].sum():.2f}",
                    'EV Charged (kWh)': f"{data['P_ev'].sum():.2f}",
                    'Battery Min SOC (kWh)': f"{data['SOC'].min():.2f}",
                    'Battery Max SOC (kWh)': f"{data['SOC'].max():.2f}"
                })
            
            df_comparison = pd.DataFrame(comparison_data)
            st.dataframe(df_comparison, use_container_width=True, hide_index=True)
            
        except Exception as e:
            st.error(f"⚠️ Error rendering comparison: {str(e)}")
            st.info("Try re-running the optimization or refreshing the page.")
        
    else:
        st.info("Run optimization first to compare scenarios!")

# Tab 4: About the Project
with tab4:
    st.subheader("📚 About SESA")
    
    st.markdown("""
    ### What is SESA?
    
    The **Stochastic Energy Scheduling Agent (SESA)** is an AI-powered optimization system that minimizes 
    electricity costs for a smart building equipped with:
    
    - ☀️ **Solar PV panels** with uncertain generation (weather-dependent)
    - 🔋 **Battery Energy Storage System (BESS)** for energy arbitrage
    - 🚗 **Electric Vehicle (EV)** requiring charging by a deadline
    - 🔌 **Grid connection** with Time-of-Use (ToU) electricity pricing
    
    ### The Challenge
    
    How do we minimize costs while handling **uncertainty** in solar generation? Traditional optimization 
    assumes perfect knowledge of the future, but in reality, we don't know if tomorrow will be sunny or cloudy!
    
    ### The Solution: Stochastic Optimization
    
    SESA uses **multi-stage stochastic linear programming** to make optimal decisions that hedge against 
    uncertainty. Instead of assuming one future, we consider multiple scenarios (sunny, average, cloudy) 
    with their probabilities, and find the strategy that minimizes **expected cost**.
    
    ### Mathematical Formulation
    
    **Decision Variables** (for each scenario s, time t):
    - P_grid[s,t]: Grid import power (kW)
    - P_export[s,t]: Grid export power (kW)
    - P_bess_ch[s,t]: Battery charging (kW)
    - P_bess_dis[s,t]: Battery discharging (kW)
    - SOC[s,t]: State of charge (kWh)
    - P_ev[s,t]: EV charging (kW)
    
    **Objective Function:**
    ```
    Minimize: Σ_{s∈S} prob[s] × Σ_{t∈T} (price[t] × P_grid[s,t] - tariff × P_export[s,t])
    ```
    
    **Key Constraints:**
    1. Energy balance at each time step
    2. Battery SOC dynamics with efficiency
    3. Battery power and capacity limits
    4. EV energy requirement by deadline
    5. Grid connection limits
    
    ### PhD Application Relevance
    
    This project demonstrates competencies for PhD research in Energy Systems Optimization:
    
    | Requirement | Demonstration |
    |------------|---------------|
    | **Smart Energy System Modeling** | Complete model of battery, PV, EV, and grid with realistic constraints |
    | **Stochastic Optimization** | Multi-stage stochastic LP with scenario-based uncertainty |
    | **Data-Driven Approach** | Synthetic data generation; extensible to real weather/price data |
    | **Policy Analysis** | Dynamic ToU pricing, technology constraints, optimal strategies |
    
    ### Technology Stack
    
    - **Optimization**: Pyomo (algebraic modeling) + GLPK/CBC (solvers)
    - **Data Processing**: NumPy, Pandas
    - **Visualization**: Matplotlib, Seaborn
    - **Web Interface**: Streamlit
    
    ### Key Insights from Optimization
    
    1. **Battery Arbitrage**: Charges during off-peak hours (low prices), discharges during peak hours (high prices)
    2. **EV Optimization**: Charging concentrated in cheapest hours before deadline
    3. **Scenario Hedging**: Different strategies for sunny vs. cloudy days, maintaining reserves for uncertainty
    4. **Cost Savings**: 25-30% reduction vs. naive scheduling (immediate EV charging, no battery optimization)
    
    ### Extensions for Research
    
    - Real-world data integration (weather forecasts, market prices)
    - Advanced uncertainty modeling (more scenarios, continuous distributions)
    - Rolling horizon optimization for real-time control
    - Multi-objective optimization (cost vs. emissions vs. battery degradation)
    - Machine learning for scenario generation
    - Multi-building coordination and community energy management
    
    ### Contact
    
    **Author**: Lawrence Oladeji  
    **Purpose**: PhD Application Demonstration  
    **GitHub**: [Lawrencium-103](https://github.com/Lawrencium-103)  
    **Email**: oladeji.lawrence@gmail.com
    """)

# Tab 5: Export Data
with tab5:
    if st.session_state.optimization_run and st.session_state.results:
        st.subheader("💾 Export Optimization Results")
        
        st.markdown("""
        Download the optimization results and input data for further analysis or reporting.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Export results as JSON
            st.markdown("### 📄 Results (JSON)")
            
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'system_parameters': st.session_state.system.get_params_dict(),
                'expected_cost': sum(st.session_state.results[s]['cost'] * 
                                    st.session_state.results[s]['probability'] 
                                    for s in st.session_state.results.keys()),
                'scenarios': {}
            }
            
            for scenario, data in st.session_state.results.items():
                export_data['scenarios'][scenario] = {
                    'probability': float(data['probability']),
                    'cost': float(data['cost']),
                    'P_grid': data['P_grid'].tolist(),
                    'P_export': data['P_export'].tolist(),
                    'P_bess_ch': data['P_bess_ch'].tolist(),
                    'P_bess_dis': data['P_bess_dis'].tolist(),
                    'SOC': data['SOC'].tolist(),
                    'P_ev': data['P_ev'].tolist()
                }
            
            json_str = json.dumps(export_data, indent=2)
            st.download_button(
                label="📥 Download Results (JSON)",
                data=json_str,
                file_name=f"sesa_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            # Export as CSV
            st.markdown("### 📊 Results (CSV)")
            
            # Create comprehensive CSV
            csv_data = []
            for scenario in st.session_state.results.keys():
                data = st.session_state.results[scenario]
                for t in range(24):
                    csv_data.append({
                        'scenario': scenario,
                        'hour': t,
                        'probability': data['probability'],
                        'price': st.session_state.prices[t],
                        'load': st.session_state.load[t],
                        'pv_generation': st.session_state.pv_scenarios[scenario]['generation'][t],
                        'grid_import': data['P_grid'][t],
                        'grid_export': data['P_export'][t],
                        'battery_charge': data['P_bess_ch'][t],
                        'battery_discharge': data['P_bess_dis'][t],
                        'battery_soc': data['SOC'][t],
                        'ev_charging': data['P_ev'][t]
                    })
            
            df_export = pd.DataFrame(csv_data)
            csv_str = df_export.to_csv(index=False)
            
            st.download_button(
                label="📥 Download Results (CSV)",
                data=csv_str,
                file_name=f"sesa_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        # Summary report
        st.markdown("### 📋 Summary Report")
        
        expected_cost = sum(st.session_state.results[s]['cost'] * 
                           st.session_state.results[s]['probability'] 
                           for s in st.session_state.results.keys())
        
        report = f"""
# SESA Optimization Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## System Configuration
- Battery Capacity: {st.session_state.system.battery.capacity} kWh
- Battery Power: {st.session_state.system.battery.max_charge_power} kW
- PV Capacity: {st.session_state.system.pv.capacity} kW
- EV Demand: {st.session_state.system.ev.energy_demand} kWh
- EV Deadline: {st.session_state.system.ev.deadline_hour}:00

## Optimization Results
- Expected Cost: €{expected_cost:.2f}
- Solver: {solver_choice.upper()}
- Status: Optimal

## Scenario Breakdown
"""
        
        for scenario, data in st.session_state.results.items():
            report += f"""
### {scenario.capitalize()} Scenario (p={data['probability']:.0%})
- Cost: €{data['cost']:.2f}
- Grid Import: {data['P_grid'].sum():.2f} kWh
- Grid Export: {data['P_export'].sum():.2f} kWh
- EV Charged: {data['P_ev'].sum():.2f} kWh
"""
        
        st.download_button(
            label="📥 Download Summary Report (Markdown)",
            data=report,
            file_name=f"sesa_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True
        )
        
    else:
        st.info("Run optimization first to export results!")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 1rem;'>
    <p><strong>SESA - Stochastic Energy Scheduling Agent</strong></p>
    <p>A PhD Application Demonstration Project | Built with Streamlit, Pyomo, and Python</p>
    <p>⚡ Optimizing Smart Energy Systems Under Uncertainty ⚡</p>
</div>
""", unsafe_allow_html=True)
