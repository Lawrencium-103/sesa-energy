"""
Stochastic Energy Scheduling Agent (SESA)
Main entry point for running the optimization

Usage:
    python main.py [--solver SOLVER] [--no-viz] [--no-save]
    
Example:
    python main.py --solver glpk
"""

import argparse
from sesa.agent import EnergySchedulingAgent
from sesa.system_model import SystemModel


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Stochastic Energy Scheduling Agent (SESA)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          # Run with default settings (GLPK solver)
  python main.py --solver cbc             # Use CBC solver
  python main.py --no-viz                 # Skip visualization
  python main.py --no-save                # Don't save results
  python main.py --quiet                  # Minimal output
        """
    )
    
    parser.add_argument('--solver', type=str, default='glpk',
                       choices=['glpk', 'cbc', 'gurobi', 'cplex'],
                       help='Optimization solver to use (default: glpk)')
    
    parser.add_argument('--no-viz', action='store_true',
                       help='Skip visualization generation')
    
    parser.add_argument('--no-save', action='store_true',
                       help='Do not save results to file')
    
    parser.add_argument('--quiet', action='store_true',
                       help='Minimal console output')
    
    parser.add_argument('--seed', type=int, default=42,
                       help='Random seed for reproducibility (default: 42)')
    
    args = parser.parse_args()
    
    # Create and run agent
    try:
        agent = EnergySchedulingAgent(seed=args.seed)
        
        results = agent.run(
            solver=args.solver,
            save_data=not args.no_save,
            save_results=not args.no_save,
            visualize=not args.no_viz,
            verbose=not args.quiet
        )
        
        if results:
            print(f"\n✓ SUCCESS: Expected cost = €{results['expected_cost']:.2f}")
            return 0
        else:
            print("\n✗ FAILED: Optimization did not complete successfully")
            return 1
            
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
