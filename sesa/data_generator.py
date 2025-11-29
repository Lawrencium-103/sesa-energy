"""
Data Generator Module
Generates synthetic but realistic input data for the SESA optimization model
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple
import os


class DataGenerator:
    """Generate synthetic data for energy scheduling optimization"""
    
    def __init__(self, seed: int = 42):
        """
        Initialize data generator
        
        Args:
            seed: Random seed for reproducibility
        """
        np.random.seed(seed)
        self.hours = 24
        
    def generate_price_profile(self) -> np.ndarray:
        """
        Generate 24-hour Time-of-Use electricity price profile
        
        Returns:
            Array of prices in €/kWh for each hour
        """
        prices = np.zeros(self.hours)
        
        # Off-peak (00:00-07:00): €0.10/kWh
        prices[0:7] = 0.10
        
        # Mid-peak morning (07:00-17:00): €0.20/kWh
        prices[7:17] = 0.20
        
        # Peak evening (17:00-21:00): €0.35/kWh
        prices[17:21] = 0.35
        
        # Mid-peak night (21:00-24:00): €0.20/kWh
        prices[21:24] = 0.20
        
        return prices
    
    def generate_load_profile(self) -> np.ndarray:
        """
        Generate typical residential load profile
        
        Returns:
            Array of load demand in kW for each hour
        """
        load = np.zeros(self.hours)
        
        # Base load throughout the day
        base_load = 0.5
        load[:] = base_load
        
        # Morning peak (07:00-09:00)
        load[7:9] = base_load + np.array([2.0, 2.5])
        
        # Daytime moderate load (09:00-17:00)
        load[9:17] = base_load + 1.0
        
        # Evening peak (18:00-22:00)
        evening_peak = np.array([3.0, 3.5, 3.8, 3.2])
        load[18:22] = base_load + evening_peak
        
        # Late evening (22:00-24:00)
        load[22:24] = base_load + 1.5
        
        return load
    
    def generate_pv_scenarios(self) -> Dict[str, Dict]:
        """
        Generate stochastic PV generation scenarios
        
        Returns:
            Dictionary with scenario names as keys, each containing:
                - 'generation': Array of PV output in kW
                - 'probability': Scenario probability
        """
        scenarios = {}
        
        # Time array for solar curve (peak at noon)
        t = np.arange(self.hours)
        
        # Solar irradiance curve (simplified sinusoidal, only during daylight)
        def solar_curve(peak_power: float) -> np.ndarray:
            pv = np.zeros(self.hours)
            # Sun rises around 6 AM, sets around 6 PM
            daylight_hours = range(6, 19)
            for h in daylight_hours:
                # Sinusoidal curve centered at noon (hour 12)
                angle = np.pi * (h - 6) / 13  # 0 to π over daylight hours
                pv[h] = peak_power * np.sin(angle)
            return pv
        
        # Scenario 1: Sunny day (30% probability)
        scenarios['sunny'] = {
            'generation': solar_curve(4.0),  # Peak 4 kW
            'probability': 0.30
        }
        
        # Scenario 2: Average day (50% probability)
        scenarios['average'] = {
            'generation': solar_curve(2.5),  # Peak 2.5 kW
            'probability': 0.50
        }
        
        # Scenario 3: Cloudy day (20% probability)
        scenarios['cloudy'] = {
            'generation': solar_curve(1.0),  # Peak 1 kW
            'probability': 0.20
        }
        
        return scenarios
    
    def generate_all_data(self) -> Tuple[np.ndarray, np.ndarray, Dict[str, Dict]]:
        """
        Generate complete dataset for optimization
        
        Returns:
            Tuple of (prices, load, pv_scenarios)
        """
        prices = self.generate_price_profile()
        load = self.generate_load_profile()
        pv_scenarios = self.generate_pv_scenarios()
        
        return prices, load, pv_scenarios
    
    def save_to_csv(self, output_dir: str = 'data/scenarios'):
        """
        Save generated data to CSV files
        
        Args:
            output_dir: Directory to save CSV files
        """
        os.makedirs(output_dir, exist_ok=True)
        
        prices, load, pv_scenarios = self.generate_all_data()
        
        # Create DataFrame for prices and load
        df_base = pd.DataFrame({
            'hour': range(self.hours),
            'price_eur_per_kwh': prices,
            'load_kw': load
        })
        df_base.to_csv(os.path.join(output_dir, 'base_data.csv'), index=False)
        
        # Create DataFrame for PV scenarios
        pv_data = {'hour': range(self.hours)}
        for scenario_name, scenario_data in pv_scenarios.items():
            pv_data[f'pv_{scenario_name}_kw'] = scenario_data['generation']
        
        df_pv = pd.DataFrame(pv_data)
        df_pv.to_csv(os.path.join(output_dir, 'pv_scenarios.csv'), index=False)
        
        # Save scenario probabilities
        prob_data = {
            'scenario': list(pv_scenarios.keys()),
            'probability': [pv_scenarios[s]['probability'] for s in pv_scenarios.keys()]
        }
        df_prob = pd.DataFrame(prob_data)
        df_prob.to_csv(os.path.join(output_dir, 'scenario_probabilities.csv'), index=False)
        
        print(f"Data saved to {output_dir}/")
        
    def plot_data(self):
        """Visualize generated data for validation"""
        import matplotlib.pyplot as plt
        
        prices, load, pv_scenarios = self.generate_all_data()
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        hours = range(self.hours)
        
        # Plot 1: Electricity prices
        axes[0].step(hours, prices, where='post', linewidth=2, color='darkblue')
        axes[0].set_ylabel('Price (€/kWh)', fontsize=11)
        axes[0].set_title('Time-of-Use Electricity Tariff', fontsize=12, fontweight='bold')
        axes[0].grid(True, alpha=0.3)
        axes[0].set_xlim(0, 23)
        
        # Plot 2: Load profile
        axes[1].plot(hours, load, linewidth=2, color='darkred', marker='o', markersize=4)
        axes[1].set_ylabel('Load (kW)', fontsize=11)
        axes[1].set_title('Residential Load Profile', fontsize=12, fontweight='bold')
        axes[1].grid(True, alpha=0.3)
        axes[1].set_xlim(0, 23)
        
        # Plot 3: PV scenarios
        for scenario_name, scenario_data in pv_scenarios.items():
            prob = scenario_data['probability']
            label = f"{scenario_name.capitalize()} (p={prob:.0%})"
            axes[2].plot(hours, scenario_data['generation'], 
                        linewidth=2, marker='s', markersize=4, label=label)
        
        axes[2].set_xlabel('Hour of Day', fontsize=11)
        axes[2].set_ylabel('PV Generation (kW)', fontsize=11)
        axes[2].set_title('Stochastic PV Generation Scenarios', fontsize=12, fontweight='bold')
        axes[2].legend(loc='upper right')
        axes[2].grid(True, alpha=0.3)
        axes[2].set_xlim(0, 23)
        
        plt.tight_layout()
        
        # Save figure
        os.makedirs('outputs/figures', exist_ok=True)
        plt.savefig('outputs/figures/input_data.png', dpi=300, bbox_inches='tight')
        print("Data visualization saved to outputs/figures/input_data.png")
        plt.close()


if __name__ == "__main__":
    # Demo usage
    generator = DataGenerator()
    
    # Generate and save data
    generator.save_to_csv()
    
    # Visualize data
    generator.plot_data()
    
    print("\nData generation complete!")
