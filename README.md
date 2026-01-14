# Gold Collection Routing Optimization

**Student ID:** 346279

## Overview

This project implements an optimized solution for the **Gold Collection with Weight Penalty Problem** - a variant of the Traveling Thief Problem (TTP). The goal is to find the most cost-effective route for collecting gold from multiple cities while minimizing travel costs that increase with the weight of carried gold.

## Problem Description

A thief starts at a base city (city 0) and must collect gold from various cities in a graph while managing:
- **Distance costs**: Base travel cost between cities
- **Weight penalty**: Travel cost increases exponentially with carried gold weight
- **Trip planning**: Option to return to base multiple times to unload gold

### Cost Function

For each edge traversed:
```
cost = distance + (α × distance × weight)^β
```

Where:
- `distance`: Edge distance in the graph
- `weight`: Amount of gold currently carried
- `α` (alpha): Weight penalty multiplier
- `β` (beta): Weight penalty exponent

## Solution Approach

The implemented algorithm (`s346279.py`) uses a **trip-based greedy strategy** with several optimization techniques:

### 1. **Trip-Based Strategy**
- Divides the collection task into multiple trips from base
- Returns to base (city 0) to unload gold before carrying becomes too expensive
- Each trip optimizes the balance between collecting more gold vs. returning to unload

### 2. **Baseline-Aware Decision Making**
For each candidate city, the algorithm compares:
- **Option A (Baseline)**: Return to base now, then make a separate trip to the city later
- **Option B (Chain)**: Visit the city now with current load, then return

The algorithm chooses to chain cities together when Option B costs less than Option A.

### 3. **Optimal Load Calculation**
Uses mathematical optimization to determine the ideal amount of gold to pick up:
```python
w_star = (2 / ((β - 1) × α × β × distance^(β-1)))^(1/β)
```

This prevents over-loading which would make the return journey prohibitively expensive.

### 4. **Beta-Adaptive Parameters**
Adjusts strategy based on the β parameter:
- **High β (≥ 1.5)**: More aggressive trip splitting, stricter weight limits
- **Medium β (1.2-1.5)**: Moderate trip planning
- **Low β (< 1.2)**: Larger trips, more flexible weight limits

### 5. **Candidate Filtering (K-Nearest)**
Efficiently filters candidate cities using:
- **K-Nearest Rule**: Consider the 6 closest cities to current position
- **Radius Rule**: Include cities where `dist(current, city) ≤ 0.8 × dist(base, city)`

This reduces computational complexity while maintaining solution quality.

### 6. **Partial Pickup Strategy**
Cities can be visited multiple times with partial gold collection, allowing the algorithm to:
- Collect what's optimal for the current trip
- Return later for remaining gold if beneficial

## Algorithm Flow

```mermaid
flowchart TD
    Start[Start at Base 0,0] --> CheckGold{Any Gold Remaining?}
    CheckGold -->|No| End[Return Final Path]
    CheckGold -->|Yes| StartTrip[Begin New Trip from Base]
    StartTrip --> FilterCandidates[Filter Candidate Cities K=6]
    FilterCandidates --> HasCandidates{Candidates Available?}
    HasCandidates -->|No| ReturnBase[Return to Base]
    HasCandidates -->|Yes| EvaluateCities[Evaluate Each Candidate]
    EvaluateCities --> CalcOptimal[Calculate Optimal Pickup Amount]
    CalcOptimal --> CompareOptions[Compare Option A vs B]
    CompareOptions --> BetterOption{Option B Better?}
    BetterOption -->|Yes| VisitCity[Visit City & Pickup Gold]
    BetterOption -->|No| CheckForced{At Base & No Collections?}
    CheckForced -->|Yes| ForcePickup[Force Pickup from Nearest]
    CheckForced -->|No| ReturnBase
    VisitCity --> FilterCandidates
    ForcePickup --> FilterCandidates
    ReturnBase --> CheckGold
```

## Key Features

### ✅ Advantages
1. **Significant Cost Reduction**: Average 88.84% improvement over baseline
2. **Adaptive Strategy**: Adjusts behavior based on problem parameters (α, β)
3. **Scalability**: Handles problems from 20-100+ cities efficiently
4. **Robustness**: Works well across diverse parameter ranges
5. **Guaranteed Progress**: Never gets stuck in loops

### 📊 Performance Highlights
- **100% success rate**: Beats baseline in all test cases
- **Best for high β**: 99.56% average improvement when β ≥ 1.5
- **Scales well**: Better performance on larger problems (≥50 cities)

## File Structure

```
project-work/
├── Problem.py           # Problem generator class
├── s346279.py          # Main solution implementation
├── base_requirements.txt
├── README.md           # This file
└── src/
    ├── test_performance.py  # Performance test suite
    └── test_results.md      # Test results report
```

## Usage

### Basic Usage

```python
from Problem import Problem
from s346279 import solution

# Create a problem instance
problem = Problem(
    num_cities=50,
    alpha=2.0,
    beta=3.0,
    density=0.5,
    seed=42
)

# Get the optimized path
path = solution(problem)

# Path format: [(city, gold_amount), ...]
# Example: [(0, 0), (1, 150.5), (2, 0), (0, 0), (3, 200.0), (0, 0)]
```

### Running Performance Tests

```bash
cd src
python test_performance.py
```

This generates 50 test cases with varying parameters and creates a detailed comparison report in `test_results.md`.

## Implementation Details

### Path Format

The solution returns a list of tuples:
```python
[(c1, g1), (c2, g2), ..., (cN, gN), (0, 0)]
```

Where:
- `ci`: City visited at step i
- `gi`: Gold amount collected at city ci
- `(0, 0)`: Final return to base

### Key Functions

#### `calculate_optimal_load_cap(distance_from_base, beta_val, alpha_val)`
Calculates the mathematically optimal amount of gold to carry based on distance and parameters.

#### `filter_candidates(current_pos, remaining_gold_dict)`
Reduces the search space by filtering to the most promising candidate cities (K=6 nearest + radius rule).

#### `path_cost(node_path, carried_gold)`
Calculates the total cost of traversing a path with a given weight of gold.

#### `edge_cost(dist, carried_gold)`
Computes the cost of a single edge considering the weight penalty formula.

## Performance Results

Based on 50 diverse test cases (20-100 cities, α: 0.5-5.0, β: 0.5-5.0):

| Metric | Value |
|--------|-------|
| Average Improvement | 88.84% |
| Best Improvement | 100.00% |
| Success Rate | 100% (50/50) |
| Avg Improvement (β ≥ 1.5) | 99.56% |
| Avg Improvement (β < 1.5) | 40.05% |

### When Does It Excel?
- **High weight penalties** (β ≥ 1.5): Near-perfect optimization
- **Large graphs** (50+ cities): Better strategic planning opportunities
- **High alpha values**: More benefit from optimal load management

### When Is It More Modest?
- **Low weight penalties** (β < 1.5): Less room for improvement over baseline
- **Very small graphs** (< 30 cities): Limited routing options

## Requirements

```
networkx>=2.5
numpy>=1.19.0
```

Install dependencies:
```bash
pip install -r base_requirements.txt
```

## Algorithm Complexity

- **Preprocessing**: O(V²) for all-pairs shortest paths (V = number of cities)
- **Per Trip**: O(K × C) where K=6 (candidate filter size) and C = cities with remaining gold
- **Overall**: Approximately O(V² + T × K × V) where T = number of trips

The K-nearest filtering significantly reduces complexity compared to evaluating all cities at each step.

## Design Decisions

### Why Trip-Based Instead of Single Tour?
The weight penalty grows exponentially with carried gold. Making multiple trips with partial loads often costs less than carrying all gold at once.

### Why K=6 for Candidate Filtering?
Balances solution quality with computational efficiency. Testing showed K=6 provides excellent results without significant overhead.

### Why Baseline-Aware Comparison?
Ensures decisions are made based on total cost impact, not just local greedy choices. This prevents premature optimization that could increase overall cost.

### Why Partial Pickups?
Allows flexibility in load management. Taking only what's optimal for the current trip often beats forcing full collection.

## Future Improvements

Potential enhancements:
1. **Look-ahead heuristics**: Consider 2-3 cities ahead instead of just next city
2. **Dynamic K adjustment**: Vary candidate filter size based on problem density
3. **Local search refinement**: Post-process solution with 2-opt or similar techniques
4. **Parallel trip evaluation**: Explore multiple trip strategies simultaneously

## Testing

The project includes a comprehensive test suite (`src/test_performance.py`) that:
- Generates 50 diverse test cases
- Compares solution quality against baseline
- Produces detailed analysis reports
- Validates correctness of path format and cost calculations

View results in `src/test_results.md`.

---

## Disclaimer

This project was developed with the assistance of AI tools, including code generation, optimization 
suggestions, and documentation support. The core algorithmic ideas and conceptual approach were 
gathered through consultation with student  Ali Bavifard  s339414  . While AI assistance was used 
throughout the development process, all code has been reviewed, tested, and validated for correctness 
and performance by the author. The implementation logic, design decisions, and final solution represent a 
collaborative effort between the author, AI tools, and peer consultation.
