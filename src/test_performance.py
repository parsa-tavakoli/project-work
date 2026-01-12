"""
Performance Test Script for Gold Collection Routing Optimization
Compares the optimized solution (s346279.py) against the baseline solution
"""

import sys
import os
import time
import numpy as np
from datetime import datetime

# Add parent directory to path to import Problem and solution
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from Problem import Problem
from s346279 import solution


def calculate_solution_cost(problem, path):
    """
    Calculate the total cost of a solution path.
    
    Args:
        problem: Problem instance
        path: List of tuples (city, gold_amount) representing the solution
    
    Returns:
        Total cost of the solution path
    """
    if not path:
        return 0.0
    
    graph = problem.graph
    alpha = problem.alpha
    beta = problem.beta
    
    total_cost = 0.0
    carried_gold = 0.0
    
    for i in range(len(path) - 1):
        current_city, pickup = path[i]
        next_city, _ = path[i + 1]
        
        # Update carried gold with pickup at current city
        carried_gold += pickup
        
        # Get distance between cities
        if current_city == next_city:
            continue
        
        # Calculate edge distance
        try:
            edge_dist = graph[current_city][next_city]['dist']
        except KeyError:
            # If no direct edge, use shortest path
            import networkx as nx
            edge_dist = nx.shortest_path_length(graph, current_city, next_city, weight='dist')
        
        # Calculate cost for this segment
        segment_cost = problem.cost([current_city, next_city], carried_gold)
        total_cost += segment_cost
        
        # If we reach base (city 0) and pick up nothing, we drop gold
        if next_city == 0:
            carried_gold = 0.0
    
    return total_cost


def generate_test_cases(num_cases=50):
    """
    Generate diverse test cases with varying parameters.
    
    Args:
        num_cases: Number of test cases to generate
    
    Returns:
        List of parameter dictionaries
    """
    np.random.seed(42)  # For reproducible test case generation
    
    test_cases = []
    for i in range(num_cases):
        params = {
            'num_cities': np.random.randint(20, 101),
            'alpha': np.random.uniform(0.5, 5.0),
            'beta': np.random.uniform(0.5, 5.0),
            'density': np.random.uniform(0.3, 0.9),
            'seed': i  # Use test case index as seed for reproducibility
        }
        test_cases.append(params)
    
    return test_cases


def run_test_case(test_num, params):
    """
    Run a single test case and return results.
    
    Args:
        test_num: Test case number
        params: Dictionary of problem parameters
    
    Returns:
        Dictionary containing test results
    """
    print(f"Running test case {test_num}...")
    
    # Create problem instance
    problem = Problem(
        num_cities=params['num_cities'],
        alpha=params['alpha'],
        beta=params['beta'],
        density=params['density'],
        seed=params['seed']
    )
    
    # Run baseline solution
    try:
        baseline_cost = problem.baseline()
    except Exception as e:
        print(f"  ERROR in baseline: {e}")
        return None
    
    # Run optimized solution
    try:
        solution_path = solution(problem)
        solution_cost = calculate_solution_cost(problem, solution_path)
    except Exception as e:
        print(f"  ERROR in solution: {e}")
        return None
    
    # Calculate improvement
    improvement = ((baseline_cost - solution_cost) / baseline_cost * 100) if baseline_cost > 0 else 0.0
    
    # Determine status
    if solution_cost < baseline_cost - 0.01:  # Small epsilon for floating point comparison
        status = "Better"
    elif solution_cost > baseline_cost + 0.01:
        status = "Worse"
    else:
        status = "Equal"
    
    result = {
        'test_num': test_num,
        'params': params,
        'baseline_cost': baseline_cost,
        'solution_cost': solution_cost,
        'improvement': improvement,
        'status': status
    }
    
    print(f"  Baseline: {baseline_cost:.2f}, Solution: {solution_cost:.2f}, Improvement: {improvement:.2f}%")
    
    return result


def generate_markdown_report(results, output_path):
    """
    Generate a markdown report from test results.
    
    Args:
        results: List of test result dictionaries
        output_path: Path to save the markdown file
    """
    with open(output_path, 'w') as f:
        f.write("# Performance Comparison Test Results\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("**Comparison:** Optimized Solution (s346279.py) vs Baseline Solution (Problem.py)\n\n")
        
        # Summary Statistics
        f.write("## Summary Statistics\n\n")
        
        total_cases = len(results)
        valid_results = [r for r in results if r is not None]
        
        if not valid_results:
            f.write("No valid results to display.\n")
            return
        
        improvements = [r['improvement'] for r in valid_results]
        avg_improvement = np.mean(improvements)
        best_improvement = max(improvements)
        worst_improvement = min(improvements)
        
        better_count = sum(1 for r in valid_results if r['status'] == 'Better')
        equal_count = sum(1 for r in valid_results if r['status'] == 'Equal')
        worse_count = sum(1 for r in valid_results if r['status'] == 'Worse')
        
        f.write(f"- **Total Test Cases:** {total_cases}\n")
        f.write(f"- **Valid Results:** {len(valid_results)}\n")
        f.write(f"- **Average Improvement:** {avg_improvement:.2f}%\n")
        f.write(f"- **Best Improvement:** {best_improvement:.2f}%\n")
        f.write(f"- **Worst Case:** {worst_improvement:.2f}%\n")
        f.write(f"- **Cases Where Solution Beats Baseline:** {better_count} ({better_count/len(valid_results)*100:.1f}%)\n")
        f.write(f"- **Cases Where Solution Equals Baseline:** {equal_count} ({equal_count/len(valid_results)*100:.1f}%)\n")
        f.write(f"- **Cases Where Solution is Worse:** {worse_count} ({worse_count/len(valid_results)*100:.1f}%)\n\n")
        
        # Detailed Results Table
        f.write("## Detailed Results\n\n")
        f.write("| Test # | Cities | Alpha | Beta | Density | Baseline Cost | Solution Cost | Improvement % | Status |\n")
        f.write("|--------|--------|-------|------|---------|---------------|---------------|---------------|--------|\n")
        
        for result in valid_results:
            params = result['params']
            f.write(f"| {result['test_num']} | ")
            f.write(f"{params['num_cities']} | ")
            f.write(f"{params['alpha']:.2f} | ")
            f.write(f"{params['beta']:.2f} | ")
            f.write(f"{params['density']:.2f} | ")
            f.write(f"{result['baseline_cost']:.2f} | ")
            f.write(f"{result['solution_cost']:.2f} | ")
            f.write(f"{result['improvement']:.2f}% | ")
            f.write(f"{result['status']} |\n")
        
        # Analysis Section
        f.write("\n## Analysis\n\n")
        
        # Group by beta ranges to see patterns
        low_beta = [r for r in valid_results if r['params']['beta'] < 1.5]
        high_beta = [r for r in valid_results if r['params']['beta'] >= 1.5]
        
        if low_beta:
            low_beta_avg = np.mean([r['improvement'] for r in low_beta])
            f.write(f"### Beta < 1.5 (n={len(low_beta)})\n")
            f.write(f"Average improvement: {low_beta_avg:.2f}%\n\n")
        
        if high_beta:
            high_beta_avg = np.mean([r['improvement'] for r in high_beta])
            f.write(f"### Beta >= 1.5 (n={len(high_beta)})\n")
            f.write(f"Average improvement: {high_beta_avg:.2f}%\n\n")
        
        # Group by city count
        small_cities = [r for r in valid_results if r['params']['num_cities'] < 50]
        large_cities = [r for r in valid_results if r['params']['num_cities'] >= 50]
        
        if small_cities:
            small_avg = np.mean([r['improvement'] for r in small_cities])
            f.write(f"### Cities < 50 (n={len(small_cities)})\n")
            f.write(f"Average improvement: {small_avg:.2f}%\n\n")
        
        if large_cities:
            large_avg = np.mean([r['improvement'] for r in large_cities])
            f.write(f"### Cities >= 50 (n={len(large_cities)})\n")
            f.write(f"Average improvement: {large_avg:.2f}%\n\n")
        
        # Best and worst cases
        best_case = max(valid_results, key=lambda r: r['improvement'])
        worst_case = min(valid_results, key=lambda r: r['improvement'])
        
        f.write("### Best Performance\n")
        f.write(f"Test #{best_case['test_num']}: {best_case['improvement']:.2f}% improvement\n")
        f.write(f"- Cities: {best_case['params']['num_cities']}, ")
        f.write(f"Alpha: {best_case['params']['alpha']:.2f}, ")
        f.write(f"Beta: {best_case['params']['beta']:.2f}, ")
        f.write(f"Density: {best_case['params']['density']:.2f}\n\n")
        
        f.write("### Worst Performance\n")
        f.write(f"Test #{worst_case['test_num']}: {worst_case['improvement']:.2f}% improvement\n")
        f.write(f"- Cities: {worst_case['params']['num_cities']}, ")
        f.write(f"Alpha: {worst_case['params']['alpha']:.2f}, ")
        f.write(f"Beta: {worst_case['params']['beta']:.2f}, ")
        f.write(f"Density: {worst_case['params']['density']:.2f}\n\n")
        
        # Observations
        f.write("### Observations\n\n")
        
        if avg_improvement > 10:
            f.write(f"- The optimized solution shows significant improvement with an average of {avg_improvement:.2f}% cost reduction.\n")
        elif avg_improvement > 0:
            f.write(f"- The optimized solution shows modest improvement with an average of {avg_improvement:.2f}% cost reduction.\n")
        else:
            f.write(f"- The optimized solution performs similarly to the baseline.\n")
        
        if worse_count > 0:
            f.write(f"- In {worse_count} cases, the optimized solution performed worse than the baseline. ")
            f.write("This may indicate areas for algorithm improvement.\n")
        
        if better_count == len(valid_results):
            f.write("- The optimized solution consistently outperforms the baseline across all test cases.\n")
        
    print(f"\nReport saved to: {output_path}")


def main():
    """Main test execution function."""
    print("=" * 70)
    print("Performance Comparison Test Suite")
    print("=" * 70)
    print()
    
    # Generate test cases
    print("Generating 50 test cases...")
    test_cases = generate_test_cases(50)
    print(f"Generated {len(test_cases)} test cases.\n")
    
    # Run all tests
    results = []
    for i, params in enumerate(test_cases, 1):
        result = run_test_case(i, params)
        if result:
            results.append(result)
        print()
    
    # Generate markdown report
    output_path = os.path.join(os.path.dirname(__file__), 'test_results.md')
    print("Generating report...")
    generate_markdown_report(results, output_path)
    
    print("\n" + "=" * 70)
    print("Test Suite Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
