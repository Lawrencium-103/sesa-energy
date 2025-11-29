# SESA Project - Quick Start Guide

## What is SESA?

The **Stochastic Energy Scheduling Agent (SESA)** is an AI-powered optimization system that minimizes electricity costs for a smart building with solar panels, battery storage, and an electric vehicle - while handling uncertainty in solar generation.

## Installation

### 1. Install Python Dependencies
```bash
cd nebular-zenith
pip install -r requirements.txt
```

### 2. Install Optimization Solver

**Option A: GLPK** (recommended)
```bash
conda install -c conda-forge glpk
```

**Option B: CBC**
```bash
conda install -c conda-forge coincbc
```

### 3. Verify Installation
```bash
python test_installation.py
```

You should see: `✓ ALL TESTS PASSED - SESA is ready to use!`

## Usage

### Run Complete Optimization
```bash
python main.py
```

This will:
1. Generate input data (prices, load, PV scenarios)
2. Build and solve stochastic optimization model
3. Analyze results
4. Create visualizations in `outputs/figures/`
5. Save results to `data/results/`

### Command-Line Options
```bash
python main.py --solver cbc      # Use CBC instead of GLPK
python main.py --no-viz          # Skip visualization
python main.py --quiet           # Minimal output
```

### Interactive Demo
```bash
jupyter notebook notebooks/demo.ipynb
```

## Expected Output

```
Expected Cost: €2.45

Scenario Breakdown:
  SUNNY (p=30%)     - Cost: €2.12
  AVERAGE (p=50%)   - Cost: €2.48
  CLOUDY (p=20%)    - Cost: €2.89
```

## Output Files

- **Visualizations**: `outputs/figures/`
  - `optimal_schedule.png` - Battery, grid, and EV schedules
  - `scenario_comparison.png` - Energy flows by scenario
  - `cost_analysis.png` - Economic analysis

- **Data**: `data/scenarios/` - Input data (CSV)
- **Results**: `data/results/` - Optimization results (JSON)

## Troubleshooting

**Problem**: `Solver not available`  
**Solution**: Install GLPK or CBC (see step 2 above)

**Problem**: `Module not found`  
**Solution**: Run `pip install -r requirements.txt`

**Problem**: Python not recognized  
**Solution**: Ensure Python is in your system PATH

## Next Steps

1. ✅ Run `test_installation.py` to verify setup
2. ✅ Run `python main.py` to see the agent in action
3. ✅ Open `notebooks/demo.ipynb` for interactive exploration
4. ✅ Read `README.md` for detailed documentation
5. ✅ Customize system parameters in `sesa/system_model.py`

## PhD Application Use

This project demonstrates:
- ✅ Smart energy system modeling
- ✅ Stochastic optimization (multi-stage LP)
- ✅ Data-driven decision making
- ✅ Scenario analysis under uncertainty

Perfect for showcasing technical competence in energy systems optimization!

## Support

For questions or issues:
1. Check `README.md` for detailed documentation
2. Review `walkthrough.md` for implementation details
3. Examine `notebooks/demo.ipynb` for examples

---

**Ready to optimize!** 🚀
