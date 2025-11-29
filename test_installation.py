"""
Quick test script to verify SESA installation and basic functionality
"""

print("="*70)
print("SESA Installation Test")
print("="*70)

# Test 1: Import all modules
print("\n1. Testing module imports...")
try:
    from sesa.data_generator import DataGenerator
    from sesa.system_model import SystemModel
    from sesa.optimizer import StochasticOptimizer
    from sesa.agent import EnergySchedulingAgent
    from sesa.visualizer import ResultsVisualizer
    print("   ✓ All modules imported successfully")
except ImportError as e:
    print(f"   ✗ Import failed: {e}")
    exit(1)

# Test 2: Check dependencies
print("\n2. Checking dependencies...")
try:
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    import pyomo.environ as pyo
    print("   ✓ All dependencies available")
except ImportError as e:
    print(f"   ✗ Dependency missing: {e}")
    exit(1)

# Test 3: Check solver availability
print("\n3. Checking optimization solver...")
try:
    from pyomo.opt import SolverFactory
    
    # Try GLPK first
    solver_glpk = SolverFactory('glpk')
    if solver_glpk.available():
        print("   ✓ GLPK solver available")
        solver_name = 'glpk'
    else:
        # Try CBC
        solver_cbc = SolverFactory('cbc')
        if solver_cbc.available():
            print("   ✓ CBC solver available")
            solver_name = 'cbc'
        else:
            print("   ⚠ No solver available. Install GLPK or CBC:")
            print("     conda install -c conda-forge glpk")
            print("     conda install -c conda-forge coincbc")
            solver_name = None
except Exception as e:
    print(f"   ✗ Solver check failed: {e}")
    solver_name = None

# Test 4: Data generation
print("\n4. Testing data generation...")
try:
    generator = DataGenerator(seed=42)
    prices, load, pv_scenarios = generator.generate_all_data()
    assert len(prices) == 24
    assert len(load) == 24
    assert len(pv_scenarios) == 3
    print(f"   ✓ Data generated: {len(pv_scenarios)} scenarios, 24 hours")
except Exception as e:
    print(f"   ✗ Data generation failed: {e}")
    exit(1)

# Test 5: System model
print("\n5. Testing system model...")
try:
    system = SystemModel()
    params = system.get_params_dict()
    assert 'battery' in params
    assert 'pv' in params
    assert 'ev' in params
    assert 'grid' in params
    print("   ✓ System model created successfully")
except Exception as e:
    print(f"   ✗ System model failed: {e}")
    exit(1)

# Test 6: Optimization model build (if solver available)
if solver_name:
    print("\n6. Testing optimization model build...")
    try:
        optimizer = StochasticOptimizer(system)
        model = optimizer.build_model(prices, load, pv_scenarios)
        
        num_vars = sum(1 for _ in model.component_data_objects(pyo.Var))
        num_constraints = sum(1 for _ in model.component_data_objects(pyo.Constraint))
        
        print(f"   ✓ Model built: {num_vars} variables, {num_constraints} constraints")
    except Exception as e:
        print(f"   ✗ Model build failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
    
    # Test 7: Solve optimization
    print("\n7. Testing optimization solve...")
    try:
        status = optimizer.solve(solver_name=solver_name, verbose=False)
        if status['optimal']:
            print(f"   ✓ Optimization solved successfully")
            print(f"     Expected cost: €{status['objective_value']:.2f}")
        else:
            print(f"   ✗ Optimization failed: {status['termination_condition']}")
    except Exception as e:
        print(f"   ✗ Solve failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
    
    # Test 8: Results extraction
    print("\n8. Testing results extraction...")
    try:
        results = optimizer.extract_results()
        assert len(results) == 3  # 3 scenarios
        print(f"   ✓ Results extracted for {len(results)} scenarios")
    except Exception as e:
        print(f"   ✗ Results extraction failed: {e}")
        exit(1)

print("\n" + "="*70)
if solver_name:
    print("✓ ALL TESTS PASSED - SESA is ready to use!")
else:
    print("⚠ PARTIAL SUCCESS - Install a solver to run optimizations")
print("="*70)
print("\nNext steps:")
print("  1. Install solver: conda install -c conda-forge glpk")
print("  2. Run demo: python main.py")
print("  3. Check outputs in: outputs/figures/")
print("="*70)
