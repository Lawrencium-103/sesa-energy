"""
Energy Scheduling Agent Module
Main agent orchestration that coordinates the entire workflow
"""

import numpy as np
from typing import Dict, Optional
import os
import json
from datetime import datetime

from .data_generator import DataGenerator
from .system_model import SystemModel
from .optimizer import StochasticOptimizer
from .visualizer import ResultsVisualizer


class EnergySchedulingAgent:
    """Main agent for stochastic energy scheduling"""
    
    def __init__(self, system_model: Optional[SystemModel] = None, seed: int = 42):
        """
        Initialize the energy scheduling agent
        
        Args:
            system_model: SystemModel instance (uses defaults if None)
            seed: Random seed for reproducibility
        """
        self.system = system_model or SystemModel()
        self.data_generator = DataGenerator(seed=seed)
        self.optimizer = None
        self.results = None
        self.prices = None
        self.load = None
        self.pv_scenarios = None
        
    def load_data(self, from_file: bool = False, data_dir: str = 'data/scenarios'):
        """
        Load or generate input data
        
        Args:
            from_file: If True, load from CSV files; if False, generate new data
            data_dir: Directory containing CSV files (if from_file=True)
        """
        if from_file:
            import pandas as pd
            
            # Load base data
            df_base = pd.read_csv(os.path.join(data_dir, 'base_data.csv'))
            self.prices = df_base['price_eur_per_kwh'].values
            self.load = df_base['load_kw'].values
            
            # Load PV scenarios
            df_pv = pd.read_csv(os.path.join(data_dir, 'pv_scenarios.csv'))
            df_prob = pd.read_csv(os.path.join(data_dir, 'scenario_probabilities.csv'))
            
            self.pv_scenarios = {}
            for _, row in df_prob.iterrows():
                scenario_name = row['scenario']
                self.pv_scenarios[scenario_name] = {
                    'generation': df_pv[f'pv_{scenario_name}_kw'].values,
                    'probability': row['probability']
                }
            
            print(f"✓ Data loaded from {data_dir}/")
        else:
            # Generate new data
            self.prices, self.load, self.pv_scenarios = self.data_generator.generate_all_data()
            print("✓ Data generated successfully")
    
    def optimize(self, solver: str = 'glpk', verbose: bool = True) -> Dict:
        """
        Run stochastic optimization
        
        Args:
            solver: Solver to use ('glpk', 'cbc', etc.)
            verbose: Print solver output
            
        Returns:
            Dictionary with optimization status
        """
        if self.prices is None or self.load is None or self.pv_scenarios is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        # Create optimizer
        self.optimizer = StochasticOptimizer(self.system)
        
        # Build model
        print("\n📊 Building optimization model...")
        self.optimizer.build_model(self.prices, self.load, self.pv_scenarios)
        self.optimizer.print_model_statistics()
        
        # Solve
        print("🔧 Solving optimization problem...")
        status = self.optimizer.solve(solver_name=solver, verbose=verbose)
        
        if status['optimal']:
            # Extract results
            self.results = self.optimizer.extract_results()
            print(f"\n✓ Optimization completed successfully!")
            print(f"   Expected cost: €{status['objective_value']:.2f}")
        else:
            print(f"\n✗ Optimization failed: {status['termination_condition']}")
        
        return status
    
    def analyze_results(self) -> Dict:
        """
        Analyze optimization results
        
        Returns:
            Dictionary with analysis metrics
        """
        if self.results is None:
            raise ValueError("No results available. Run optimize() first.")
        
        analysis = {
            'expected_cost': 0.0,
            'scenarios': {},
            'summary': {}
        }
        
        # Calculate expected cost
        for scenario, data in self.results.items():
            prob = data['probability']
            cost = data['cost']
            analysis['expected_cost'] += prob * cost
            
            # Scenario-specific metrics
            total_grid_import = data['P_grid'].sum()
            total_grid_export = data['P_export'].sum()
            total_pv_used = self.pv_scenarios[scenario]['generation'].sum()
            total_ev_charged = data['P_ev'].sum()
            max_soc = data['SOC'].max()
            min_soc = data['SOC'].min()
            
            analysis['scenarios'][scenario] = {
                'probability': prob,
                'cost': cost,
                'grid_import_kwh': total_grid_import,
                'grid_export_kwh': total_grid_export,
                'pv_generation_kwh': total_pv_used,
                'ev_charged_kwh': total_ev_charged,
                'battery_max_soc': max_soc,
                'battery_min_soc': min_soc,
            }
        
        # Overall summary
        analysis['summary'] = {
            'expected_cost_eur': analysis['expected_cost'],
            'num_scenarios': len(self.results),
            'optimization_horizon_hours': len(self.prices),
        }
        
        return analysis
    
    def print_results_summary(self):
        """Print a formatted summary of results"""
        if self.results is None:
            raise ValueError("No results available. Run optimize() first.")
        
        analysis = self.analyze_results()
        
        print("\n" + "="*70)
        print("OPTIMIZATION RESULTS SUMMARY")
        print("="*70)
        
        print(f"\n💰 EXPECTED COST: €{analysis['expected_cost']:.2f}")
        
        print(f"\n📈 SCENARIO BREAKDOWN:")
        for scenario, metrics in analysis['scenarios'].items():
            print(f"\n  {scenario.upper()} (probability: {metrics['probability']:.0%})")
            print(f"    Cost:              €{metrics['cost']:.2f}")
            print(f"    Grid Import:       {metrics['grid_import_kwh']:.2f} kWh")
            print(f"    Grid Export:       {metrics['grid_export_kwh']:.2f} kWh")
            print(f"    PV Generation:     {metrics['pv_generation_kwh']:.2f} kWh")
            print(f"    EV Charged:        {metrics['ev_charged_kwh']:.2f} kWh")
            print(f"    Battery SOC Range: {metrics['battery_min_soc']:.2f} - {metrics['battery_max_soc']:.2f} kWh")
        
        print("\n" + "="*70)
    
    def visualize_results(self, output_dir: str = 'outputs/figures'):
        """
        Create visualizations of results
        
        Args:
            output_dir: Directory to save figures
        """
        if self.results is None:
            raise ValueError("No results available. Run optimize() first.")
        
        print(f"\n📊 Generating visualizations...")
        
        visualizer = ResultsVisualizer(
            results=self.results,
            prices=self.prices,
            load=self.load,
            pv_scenarios=self.pv_scenarios,
            system=self.system
        )
        
        # Create all visualizations
        visualizer.plot_optimal_schedule(output_dir=output_dir)
        visualizer.plot_scenario_comparison(output_dir=output_dir)
        visualizer.plot_cost_analysis(output_dir=output_dir)
        
        print(f"✓ Visualizations saved to {output_dir}/")
    
    def save_results(self, output_dir: str = 'data/results'):
        """
        Save results to JSON file
        
        Args:
            output_dir: Directory to save results
        """
        if self.results is None:
            raise ValueError("No results available. Run optimize() first.")
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Prepare results for JSON serialization
        results_json = {
            'timestamp': datetime.now().isoformat(),
            'system_parameters': self.system.get_params_dict(),
            'expected_cost': self.analyze_results()['expected_cost'],
            'scenarios': {}
        }
        
        for scenario, data in self.results.items():
            results_json['scenarios'][scenario] = {
                'probability': float(data['probability']),
                'cost': float(data['cost']),
                'P_grid': data['P_grid'].tolist(),
                'P_export': data['P_export'].tolist(),
                'P_bess_ch': data['P_bess_ch'].tolist(),
                'P_bess_dis': data['P_bess_dis'].tolist(),
                'SOC': data['SOC'].tolist(),
                'P_ev': data['P_ev'].tolist(),
            }
        
        # Save to file
        filename = os.path.join(output_dir, f'results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        with open(filename, 'w') as f:
            json.dump(results_json, f, indent=2)
        
        print(f"✓ Results saved to {filename}")
    
    def run(self, 
            solver: str = 'glpk',
            save_data: bool = True,
            save_results: bool = True,
            visualize: bool = True,
            verbose: bool = True) -> Dict:
        """
        Execute complete workflow
        
        Args:
            solver: Solver to use
            save_data: Save generated data to CSV
            save_results: Save optimization results to JSON
            visualize: Create visualizations
            verbose: Print detailed output
            
        Returns:
            Dictionary with analysis results
        """
        print("\n" + "🤖 " + "="*68)
        print("   STOCHASTIC ENERGY SCHEDULING AGENT (SESA)")
        print("   " + "="*68)
        
        # Step 1: System configuration
        print("\n📋 STEP 1: System Configuration")
        self.system.print_summary()
        
        # Step 2: Data generation
        print("\n📋 STEP 2: Data Generation")
        self.load_data(from_file=False)
        
        if save_data:
            self.data_generator.save_to_csv()
            self.data_generator.plot_data()
        
        # Step 3: Optimization
        print("\n📋 STEP 3: Stochastic Optimization")
        status = self.optimize(solver=solver, verbose=verbose)
        
        if not status['optimal']:
            print("\n✗ Optimization failed. Exiting.")
            return {}
        
        # Step 4: Analysis
        print("\n📋 STEP 4: Results Analysis")
        self.print_results_summary()
        analysis = self.analyze_results()
        
        # Step 5: Visualization
        if visualize:
            print("\n📋 STEP 5: Visualization")
            self.visualize_results()
        
        # Step 6: Save results
        if save_results:
            print("\n📋 STEP 6: Saving Results")
            self.save_results()
        
        print("\n" + "="*70)
        print("✓ AGENT EXECUTION COMPLETED SUCCESSFULLY")
        print("="*70 + "\n")
        
        return analysis


if __name__ == "__main__":
    # Demo usage
    agent = EnergySchedulingAgent()
    results = agent.run(solver='glpk', verbose=True)
