"""
Stochastic Optimizer Module
Implements multi-stage stochastic linear programming using Pyomo
"""

import pyomo.environ as pyo
from pyomo.opt import SolverFactory
import numpy as np
from typing import Dict, Tuple, List
from .system_model import SystemModel


class StochasticOptimizer:
    """Stochastic optimization engine for energy scheduling"""
    
    def __init__(self, system_model: SystemModel):
        """
        Initialize optimizer
        
        Args:
            system_model: SystemModel instance with all parameters
        """
        self.system = system_model
        self.model = None
        self.results = None
        
    def build_model(self, 
                    prices: np.ndarray,
                    load: np.ndarray,
                    pv_scenarios: Dict[str, Dict]) -> pyo.ConcreteModel:
        """
        Build Pyomo optimization model
        
        Args:
            prices: Array of electricity prices (€/kWh) for each hour
            load: Array of load demand (kW) for each hour
            pv_scenarios: Dictionary of PV scenarios with generation and probability
            
        Returns:
            Pyomo ConcreteModel ready to solve
        """
        model = pyo.ConcreteModel(name="SESA_Stochastic_Optimization")
        
        # ===== SETS =====
        model.S = pyo.Set(initialize=list(pv_scenarios.keys()), doc="Scenarios")
        model.T = pyo.Set(initialize=range(len(prices)), doc="Time periods (hours)")
        
        # ===== PARAMETERS =====
        # Scenario probabilities
        prob_dict = {s: pv_scenarios[s]['probability'] for s in pv_scenarios.keys()}
        model.prob = pyo.Param(model.S, initialize=prob_dict, doc="Scenario probability")
        
        # Price profile
        price_dict = {t: prices[t] for t in range(len(prices))}
        model.price = pyo.Param(model.T, initialize=price_dict, doc="Electricity price (€/kWh)")
        
        # Load profile (renamed to 'demand' to avoid Pyomo reserved word 'load')
        load_dict = {t: load[t] for t in range(len(load))}
        model.demand = pyo.Param(model.T, initialize=load_dict, doc="Load demand (kW)")
        
        # PV generation (scenario-dependent)
        pv_dict = {(s, t): pv_scenarios[s]['generation'][t] 
                   for s in pv_scenarios.keys() 
                   for t in range(len(prices))}
        model.pv_gen = pyo.Param(model.S, model.T, initialize=pv_dict, doc="PV generation (kW)")
        
        # System parameters
        model.bess_capacity = pyo.Param(initialize=self.system.battery.capacity)
        model.bess_max_ch = pyo.Param(initialize=self.system.battery.max_charge_power)
        model.bess_max_dis = pyo.Param(initialize=self.system.battery.max_discharge_power)
        model.bess_eff_ch = pyo.Param(initialize=self.system.battery.charge_efficiency)
        model.bess_eff_dis = pyo.Param(initialize=self.system.battery.discharge_efficiency)
        model.bess_init_soc = pyo.Param(initialize=self.system.battery.initial_soc)
        model.bess_min_soc = pyo.Param(initialize=self.system.battery.min_soc)
        model.bess_max_soc = pyo.Param(initialize=self.system.battery.max_soc)
        
        model.ev_demand = pyo.Param(initialize=self.system.ev.energy_demand)
        model.ev_max_rate = pyo.Param(initialize=self.system.ev.max_charge_rate)
        model.ev_deadline = pyo.Param(initialize=self.system.ev.deadline_hour)
        
        model.grid_max_import = pyo.Param(initialize=self.system.grid.max_import)
        model.grid_max_export = pyo.Param(initialize=self.system.grid.max_export)
        model.feed_in_tariff = pyo.Param(initialize=self.system.grid.feed_in_tariff)
        
        # ===== DECISION VARIABLES =====
        model.P_grid = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                               doc="Grid import power (kW)")
        model.P_export = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                                 doc="Grid export power (kW)")
        model.P_bess_ch = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                                  doc="Battery charge power (kW)")
        model.P_bess_dis = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                                   doc="Battery discharge power (kW)")
        model.SOC = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                           doc="Battery state of charge (kWh)")
        model.P_ev = pyo.Var(model.S, model.T, domain=pyo.NonNegativeReals, 
                            doc="EV charging power (kW)")
        
        # ===== OBJECTIVE FUNCTION =====
        def objective_rule(m):
            """Minimize expected electricity cost across all scenarios"""
            return sum(m.prob[s] * sum(m.price[t] * m.P_grid[s, t] - 
                                       m.feed_in_tariff * m.P_export[s, t]
                                       for t in m.T)
                      for s in m.S)
        
        model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize, 
                                        doc="Expected total cost (€)")
        
        # ===== CONSTRAINTS =====
        
        # 1. Energy Balance Constraint
        def energy_balance_rule(m, s, t):
            """Energy balance at each time step"""
            return (m.P_grid[s, t] - m.P_export[s, t] + m.pv_gen[s, t] + 
                   m.P_bess_dis[s, t] - m.P_bess_ch[s, t] - m.P_ev[s, t] == m.demand[t])
        
        model.energy_balance = pyo.Constraint(model.S, model.T, rule=energy_balance_rule,
                                             doc="Energy balance")
        
        # 2. Battery State of Charge Dynamics
        def soc_dynamics_rule(m, s, t):
            """Battery SOC evolution"""
            if t == 0:
                return m.SOC[s, t] == m.bess_init_soc + m.bess_eff_ch * m.P_bess_ch[s, t] - m.P_bess_dis[s, t] / m.bess_eff_dis
            else:
                return m.SOC[s, t] == m.SOC[s, t-1] + m.bess_eff_ch * m.P_bess_ch[s, t] - m.P_bess_dis[s, t] / m.bess_eff_dis
        
        model.soc_dynamics = pyo.Constraint(model.S, model.T, rule=soc_dynamics_rule,
                                           doc="Battery SOC dynamics")
        
        # 3. Battery SOC Limits
        def soc_min_rule(m, s, t):
            return m.SOC[s, t] >= m.bess_min_soc
        
        def soc_max_rule(m, s, t):
            return m.SOC[s, t] <= m.bess_max_soc
        
        model.soc_min = pyo.Constraint(model.S, model.T, rule=soc_min_rule,
                                      doc="Minimum SOC")
        model.soc_max = pyo.Constraint(model.S, model.T, rule=soc_max_rule,
                                      doc="Maximum SOC")
        
        # 4. Battery Charge/Discharge Power Limits
        def bess_charge_limit_rule(m, s, t):
            return m.P_bess_ch[s, t] <= m.bess_max_ch
        
        def bess_discharge_limit_rule(m, s, t):
            return m.P_bess_dis[s, t] <= m.bess_max_dis
        
        model.bess_charge_limit = pyo.Constraint(model.S, model.T, rule=bess_charge_limit_rule,
                                                doc="Battery charge power limit")
        model.bess_discharge_limit = pyo.Constraint(model.S, model.T, rule=bess_discharge_limit_rule,
                                                   doc="Battery discharge power limit")
        
        # 5. EV Charging Requirements
        def ev_total_energy_rule(m, s):
            """EV must receive required energy by deadline"""
            return sum(m.P_ev[s, t] for t in m.T if t < m.ev_deadline) >= m.ev_demand
        
        model.ev_total_energy = pyo.Constraint(model.S, rule=ev_total_energy_rule,
                                              doc="EV total energy requirement")
        
        def ev_charge_rate_limit_rule(m, s, t):
            """EV charging power limit"""
            return m.P_ev[s, t] <= m.ev_max_rate
        
        model.ev_charge_rate_limit = pyo.Constraint(model.S, model.T, rule=ev_charge_rate_limit_rule,
                                                   doc="EV charge rate limit")
        
        def ev_deadline_rule(m, s, t):
            """No EV charging after deadline"""
            if t >= pyo.value(m.ev_deadline):
                return m.P_ev[s, t] == 0
            else:
                return pyo.Constraint.Skip
        
        model.ev_deadline_constraint = pyo.Constraint(model.S, model.T, rule=ev_deadline_rule,
                                                      doc="EV charging deadline")
        
        # 6. Grid Connection Limits
        def grid_import_limit_rule(m, s, t):
            return m.P_grid[s, t] <= m.grid_max_import
        
        def grid_export_limit_rule(m, s, t):
            return m.P_export[s, t] <= m.grid_max_export
        
        model.grid_import_limit = pyo.Constraint(model.S, model.T, rule=grid_import_limit_rule,
                                                doc="Grid import limit")
        model.grid_export_limit = pyo.Constraint(model.S, model.T, rule=grid_export_limit_rule,
                                                doc="Grid export limit")
        
        self.model = model
        return model
    
    def solve(self, solver_name: str = 'glpk', verbose: bool = True) -> Dict:
        """
        Solve the optimization problem
        
        Args:
            solver_name: Solver to use ('glpk', 'cbc', 'gurobi', etc.)
            verbose: Print solver output
            
        Returns:
            Dictionary with solution status and results
        """
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        # Create solver
        solver = SolverFactory(solver_name)
        
        if solver is None:
            raise ValueError(f"Solver '{solver_name}' not available. "
                           "Install it using: conda install -c conda-forge {solver_name}")
        
        # Solve
        if verbose:
            print(f"\n{'='*60}")
            print(f"Solving optimization problem with {solver_name.upper()}...")
            print(f"{'='*60}")
        
        self.results = solver.solve(self.model, tee=verbose)
        
        # Check solution status
        status = {
            'solver': solver_name,
            'termination_condition': str(self.results.solver.termination_condition),
            'optimal': self.results.solver.termination_condition == pyo.TerminationCondition.optimal,
            'objective_value': pyo.value(self.model.total_cost) if self.results.solver.termination_condition == pyo.TerminationCondition.optimal else None
        }
        
        if verbose:
            print(f"\nSolution Status: {status['termination_condition']}")
            if status['optimal']:
                print(f"Optimal Expected Cost: €{status['objective_value']:.2f}")
            print(f"{'='*60}\n")
        
        return status
    
    def extract_results(self) -> Dict[str, Dict]:
        """
        Extract solution from solved model
        
        Returns:
            Dictionary with results for each scenario
        """
        if self.model is None or self.results is None:
            raise ValueError("Model not solved. Call solve() first.")
        
        if self.results.solver.termination_condition != pyo.TerminationCondition.optimal:
            raise ValueError("No optimal solution found.")
        
        results = {}
        
        for s in self.model.S:
            scenario_results = {
                'P_grid': np.array([pyo.value(self.model.P_grid[s, t]) for t in self.model.T]),
                'P_export': np.array([pyo.value(self.model.P_export[s, t]) for t in self.model.T]),
                'P_bess_ch': np.array([pyo.value(self.model.P_bess_ch[s, t]) for t in self.model.T]),
                'P_bess_dis': np.array([pyo.value(self.model.P_bess_dis[s, t]) for t in self.model.T]),
                'SOC': np.array([pyo.value(self.model.SOC[s, t]) for t in self.model.T]),
                'P_ev': np.array([pyo.value(self.model.P_ev[s, t]) for t in self.model.T]),
                'probability': pyo.value(self.model.prob[s]),
                'cost': sum(pyo.value(self.model.price[t] * self.model.P_grid[s, t] - 
                               self.model.feed_in_tariff * self.model.P_export[s, t])
                           for t in self.model.T)
            }
            results[s] = scenario_results
        
        return results
    
    def print_model_statistics(self):
        """Print model size and statistics"""
        if self.model is None:
            raise ValueError("Model not built.")
        
        num_scenarios = len(self.model.S)
        num_time_periods = len(self.model.T)
        num_vars = sum(1 for _ in self.model.component_data_objects(pyo.Var))
        num_constraints = sum(1 for _ in self.model.component_data_objects(pyo.Constraint))
        
        print(f"\n{'='*60}")
        print("MODEL STATISTICS")
        print(f"{'='*60}")
        print(f"Scenarios:        {num_scenarios}")
        print(f"Time Periods:     {num_time_periods}")
        print(f"Variables:        {num_vars}")
        print(f"Constraints:      {num_constraints}")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    from data_generator import DataGenerator
    
    # Demo usage
    print("Stochastic Optimizer Demo")
    print("=" * 60)
    
    # Generate data
    generator = DataGenerator()
    prices, load, pv_scenarios = generator.generate_all_data()
    
    # Create system model
    system = SystemModel()
    
    # Create and build optimizer
    optimizer = StochasticOptimizer(system)
    model = optimizer.build_model(prices, load, pv_scenarios)
    
    # Print statistics
    optimizer.print_model_statistics()
    
    # Solve
    status = optimizer.solve(solver_name='glpk', verbose=True)
    
    if status['optimal']:
        results = optimizer.extract_results()
        print(f"\nOptimization successful!")
        print(f"Expected cost: €{status['objective_value']:.2f}")
        
        for scenario, data in results.items():
            print(f"\n{scenario.upper()} scenario (p={data['probability']:.0%}):")
            print(f"  Cost: €{data['cost']:.2f}")
            print(f"  Total EV charging: {data['P_ev'].sum():.2f} kWh")
