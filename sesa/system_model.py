"""
System Model Module
Defines energy system parameters and constraints
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class BatteryParams:
    """Battery Energy Storage System parameters"""
    capacity: float = 10.0              # kWh
    max_charge_power: float = 3.0       # kW
    max_discharge_power: float = 3.0    # kW
    efficiency: float = 0.95            # Round-trip efficiency (sqrt for charge/discharge)
    initial_soc: float = 5.0            # kWh
    min_soc: float = 1.0                # kWh
    max_soc: float = 10.0               # kWh
    
    @property
    def charge_efficiency(self) -> float:
        """Charging efficiency"""
        return self.efficiency ** 0.5
    
    @property
    def discharge_efficiency(self) -> float:
        """Discharging efficiency"""
        return self.efficiency ** 0.5


@dataclass
class PVParams:
    """Photovoltaic system parameters"""
    capacity: float = 5.0               # kW (installed capacity)


@dataclass
class EVParams:
    """Electric Vehicle charging parameters"""
    energy_demand: float = 7.0          # kWh (total energy needed)
    max_charge_rate: float = 3.5        # kW (max charging power)
    deadline_hour: int = 7              # Hour by which EV must be fully charged (7 AM)
    start_hour: int = 0                 # Hour from which EV can start charging


@dataclass
class GridParams:
    """Grid connection parameters"""
    max_import: float = 10.0            # kW (maximum import power)
    max_export: float = 5.0             # kW (maximum export power)
    feed_in_tariff: float = 0.05        # €/kWh (payment for exported energy)


class SystemModel:
    """Complete energy system model with all parameters"""
    
    def __init__(self,
                 battery: BatteryParams = None,
                 pv: PVParams = None,
                 ev: EVParams = None,
                 grid: GridParams = None):
        """
        Initialize system model
        
        Args:
            battery: Battery parameters (uses defaults if None)
            pv: PV parameters (uses defaults if None)
            ev: EV parameters (uses defaults if None)
            grid: Grid parameters (uses defaults if None)
        """
        self.battery = battery or BatteryParams()
        self.pv = pv or PVParams()
        self.ev = ev or EVParams()
        self.grid = grid or GridParams()
        
    def get_params_dict(self) -> Dict:
        """
        Get all parameters as a dictionary for easy access
        
        Returns:
            Dictionary with all system parameters
        """
        return {
            'battery': {
                'capacity': self.battery.capacity,
                'max_charge_power': self.battery.max_charge_power,
                'max_discharge_power': self.battery.max_discharge_power,
                'efficiency': self.battery.efficiency,
                'charge_efficiency': self.battery.charge_efficiency,
                'discharge_efficiency': self.battery.discharge_efficiency,
                'initial_soc': self.battery.initial_soc,
                'min_soc': self.battery.min_soc,
                'max_soc': self.battery.max_soc,
            },
            'pv': {
                'capacity': self.pv.capacity,
            },
            'ev': {
                'energy_demand': self.ev.energy_demand,
                'max_charge_rate': self.ev.max_charge_rate,
                'deadline_hour': self.ev.deadline_hour,
                'start_hour': self.ev.start_hour,
            },
            'grid': {
                'max_import': self.grid.max_import,
                'max_export': self.grid.max_export,
                'feed_in_tariff': self.grid.feed_in_tariff,
            }
        }
    
    def print_summary(self):
        """Print a summary of system parameters"""
        print("=" * 60)
        print("ENERGY SYSTEM CONFIGURATION")
        print("=" * 60)
        
        print("\n📦 BATTERY ENERGY STORAGE SYSTEM (BESS)")
        print(f"  Capacity:              {self.battery.capacity} kWh")
        print(f"  Max Charge Power:      {self.battery.max_charge_power} kW")
        print(f"  Max Discharge Power:   {self.battery.max_discharge_power} kW")
        print(f"  Round-trip Efficiency: {self.battery.efficiency * 100:.1f}%")
        print(f"  Initial SOC:           {self.battery.initial_soc} kWh")
        print(f"  SOC Range:             {self.battery.min_soc} - {self.battery.max_soc} kWh")
        
        print("\n☀️  PHOTOVOLTAIC (PV) SYSTEM")
        print(f"  Installed Capacity:    {self.pv.capacity} kW")
        
        print("\n🚗 ELECTRIC VEHICLE (EV)")
        print(f"  Energy Demand:         {self.ev.energy_demand} kWh")
        print(f"  Max Charge Rate:       {self.ev.max_charge_rate} kW")
        print(f"  Charging Window:       {self.ev.start_hour}:00 - {self.ev.deadline_hour}:00")
        
        print("\n🔌 GRID CONNECTION")
        print(f"  Max Import:            {self.grid.max_import} kW")
        print(f"  Max Export:            {self.grid.max_export} kW")
        print(f"  Feed-in Tariff:        €{self.grid.feed_in_tariff}/kWh")
        
        print("=" * 60)


if __name__ == "__main__":
    # Demo usage
    system = SystemModel()
    system.print_summary()
