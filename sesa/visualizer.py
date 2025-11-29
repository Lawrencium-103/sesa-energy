"""
Results Visualizer Module
Creates publication-quality visualizations of optimization results
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict
import os

# Set style
sns.set_style("whitegrid")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10


class ResultsVisualizer:
    """Visualization tools for SESA results"""
    
    def __init__(self, results: Dict, prices: np.ndarray, load: np.ndarray,
                 pv_scenarios: Dict, system):
        """
        Initialize visualizer
        
        Args:
            results: Optimization results from StochasticOptimizer
            prices: Price profile
            load: Load profile
            pv_scenarios: PV generation scenarios
            system: SystemModel instance
        """
        self.results = results
        self.prices = prices
        self.load = load
        self.pv_scenarios = pv_scenarios
        self.system = system
        self.hours = range(len(prices))
        
    def plot_optimal_schedule(self, output_dir: str = 'outputs/figures'):
        """Create comprehensive dashboard of optimal schedules"""
        os.makedirs(output_dir, exist_ok=True)
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle('Optimal Energy Scheduling Strategy', fontsize=16, fontweight='bold', y=0.995)
        
        scenarios = list(self.results.keys())
        colors = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
        
        # Panel 1: Battery Charge/Discharge
        ax1 = axes[0, 0]
        for scenario in scenarios:
            data = self.results[scenario]
            prob = data['probability']
            color = colors.get(scenario, 'gray')
            
            # Net battery power (positive = charging, negative = discharging)
            net_bess = data['P_bess_ch'] - data['P_bess_dis']
            ax1.plot(self.hours, net_bess, label=f"{scenario.capitalize()} (p={prob:.0%})",
                    linewidth=2.5, marker='o', markersize=4, color=color, alpha=0.8)
        
        ax1.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
        ax1.set_ylabel('Battery Power (kW)', fontsize=11, fontweight='bold')
        ax1.set_title('Battery Charge/Discharge Schedule', fontsize=12, fontweight='bold')
        ax1.legend(loc='upper right', framealpha=0.9)
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(0, 23)
        
        # Panel 2: Battery State of Charge
        ax2 = axes[0, 1]
        for scenario in scenarios:
            data = self.results[scenario]
            prob = data['probability']
            color = colors.get(scenario, 'gray')
            
            ax2.plot(self.hours, data['SOC'], label=f"{scenario.capitalize()} (p={prob:.0%})",
                    linewidth=2.5, marker='s', markersize=4, color=color, alpha=0.8)
        
        ax2.axhline(y=self.system.battery.min_soc, color='red', linestyle='--', 
                   linewidth=1.5, alpha=0.6, label='Min SOC')
        ax2.axhline(y=self.system.battery.max_soc, color='red', linestyle='--', 
                   linewidth=1.5, alpha=0.6, label='Max SOC')
        ax2.set_ylabel('State of Charge (kWh)', fontsize=11, fontweight='bold')
        ax2.set_title('Battery State of Charge Evolution', fontsize=12, fontweight='bold')
        ax2.legend(loc='upper right', framealpha=0.9)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(0, 23)
        
        # Panel 3: Grid Exchange
        ax3 = axes[1, 0]
        for scenario in scenarios:
            data = self.results[scenario]
            prob = data['probability']
            color = colors.get(scenario, 'gray')
            
            # Net grid power (positive = import, negative = export)
            net_grid = data['P_grid'] - data['P_export']
            ax3.plot(self.hours, net_grid, label=f"{scenario.capitalize()} (p={prob:.0%})",
                    linewidth=2.5, marker='^', markersize=4, color=color, alpha=0.8)
        
        ax3.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
        ax3.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Grid Power (kW)', fontsize=11, fontweight='bold')
        ax3.set_title('Grid Import/Export Pattern', fontsize=12, fontweight='bold')
        ax3.legend(loc='upper right', framealpha=0.9)
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim(0, 23)
        
        # Panel 4: EV Charging Schedule
        ax4 = axes[1, 1]
        for scenario in scenarios:
            data = self.results[scenario]
            prob = data['probability']
            color = colors.get(scenario, 'gray')
            
            ax4.bar(np.array(self.hours) + scenarios.index(scenario)*0.25, data['P_ev'], 
                   width=0.25, label=f"{scenario.capitalize()} (p={prob:.0%})",
                   color=color, alpha=0.8)
        
        ax4.axvline(x=self.system.ev.deadline_hour, color='red', linestyle='--',
                   linewidth=2, alpha=0.7, label=f'Deadline ({self.system.ev.deadline_hour}:00)')
        ax4.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
        ax4.set_ylabel('EV Charging Power (kW)', fontsize=11, fontweight='bold')
        ax4.set_title('EV Charging Schedule', fontsize=12, fontweight='bold')
        ax4.legend(loc='upper right', framealpha=0.9)
        ax4.grid(True, alpha=0.3, axis='y')
        ax4.set_xlim(-0.5, 23.5)
        
        plt.tight_layout()
        filename = os.path.join(output_dir, 'optimal_schedule.png')
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename}")
        plt.close()
    
    def plot_scenario_comparison(self, output_dir: str = 'outputs/figures'):
        """Create scenario comparison visualization"""
        os.makedirs(output_dir, exist_ok=True)
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        fig.suptitle('Energy Flow Comparison Across Scenarios', fontsize=16, fontweight='bold')
        
        scenarios = list(self.results.keys())
        colors_dict = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
        
        for idx, scenario in enumerate(scenarios):
            ax = axes[idx]
            data = self.results[scenario]
            prob = data['probability']
            
            # Calculate energy sources
            pv_gen = self.pv_scenarios[scenario]['generation']
            bess_discharge = data['P_bess_dis']
            grid_import = data['P_grid']
            
            # Stack the sources
            ax.fill_between(self.hours, 0, pv_gen, alpha=0.7, color='#FFD700', label='PV')
            ax.fill_between(self.hours, pv_gen, pv_gen + bess_discharge, 
                           alpha=0.7, color='#4169E1', label='Battery')
            ax.fill_between(self.hours, pv_gen + bess_discharge, 
                           pv_gen + bess_discharge + grid_import,
                           alpha=0.7, color='#DC143C', label='Grid')
            
            # Plot load
            ax.plot(self.hours, self.load, color='black', linewidth=2.5, 
                   linestyle='--', label='Load', alpha=0.8)
            
            # Overlay price as background
            ax2 = ax.twinx()
            ax2.fill_between(self.hours, 0, self.prices, alpha=0.15, color='gray')
            ax2.set_ylabel('Price (€/kWh)', fontsize=9, color='gray')
            ax2.tick_params(axis='y', labelcolor='gray')
            
            ax.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
            ax.set_ylabel('Power (kW)', fontsize=11, fontweight='bold')
            ax.set_title(f'{scenario.upper()}\n(p={prob:.0%}, Cost=€{data["cost"]:.2f})', 
                        fontsize=12, fontweight='bold')
            ax.legend(loc='upper left', framealpha=0.9)
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 23)
        
        plt.tight_layout()
        filename = os.path.join(output_dir, 'scenario_comparison.png')
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename}")
        plt.close()
    
    def plot_cost_analysis(self, output_dir: str = 'outputs/figures'):
        """Create cost analysis visualization"""
        os.makedirs(output_dir, exist_ok=True)
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle('Economic Analysis', fontsize=16, fontweight='bold')
        
        scenarios = list(self.results.keys())
        colors = {'sunny': '#FDB462', 'average': '#80B1D3', 'cloudy': '#8DD3C7'}
        
        # Panel 1: Cost breakdown by scenario
        ax1 = axes[0]
        costs = [self.results[s]['cost'] for s in scenarios]
        probs = [self.results[s]['probability'] for s in scenarios]
        scenario_colors = [colors.get(s, 'gray') for s in scenarios]
        
        bars = ax1.bar(range(len(scenarios)), costs, color=scenario_colors, alpha=0.8, edgecolor='black')
        
        # Add probability labels on bars
        for i, (bar, prob) in enumerate(zip(bars, probs)):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'p={prob:.0%}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Add expected cost line
        expected_cost = sum(c * p for c, p in zip(costs, probs))
        ax1.axhline(y=expected_cost, color='red', linestyle='--', linewidth=2.5, 
                   label=f'Expected Cost: €{expected_cost:.2f}')
        
        ax1.set_xticks(range(len(scenarios)))
        ax1.set_xticklabels([s.capitalize() for s in scenarios], fontsize=11)
        ax1.set_ylabel('Cost (€)', fontsize=11, fontweight='bold')
        ax1.set_title('Cost by Scenario', fontsize=12, fontweight='bold')
        ax1.legend(loc='upper right', framealpha=0.9)
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Panel 2: Hourly cost contribution
        ax2 = axes[1]
        
        for scenario in scenarios:
            data = self.results[scenario]
            prob = data['probability']
            color = colors.get(scenario, 'gray')
            
            # Hourly cost = price * grid_import - feed_in_tariff * grid_export
            hourly_cost = (self.prices * data['P_grid'] - 
                          self.system.grid.feed_in_tariff * data['P_export'])
            
            ax2.plot(self.hours, hourly_cost, label=f"{scenario.capitalize()} (p={prob:.0%})",
                    linewidth=2.5, marker='o', markersize=4, color=color, alpha=0.8)
        
        ax2.axhline(y=0, color='black', linestyle='--', linewidth=1, alpha=0.5)
        ax2.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Hourly Cost (€)', fontsize=11, fontweight='bold')
        ax2.set_title('Hourly Cost Contribution', fontsize=12, fontweight='bold')
        ax2.legend(loc='upper right', framealpha=0.9)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(0, 23)
        
        plt.tight_layout()
        filename = os.path.join(output_dir, 'cost_analysis.png')
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved: {filename}")
        plt.close()


if __name__ == "__main__":
    print("Visualizer module - use through EnergySchedulingAgent")
