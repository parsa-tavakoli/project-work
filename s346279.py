from Problem import Problem
import networkx as nx

def solution(p: Problem):
    """
    Gold Collection Routing Optimization with Trip-Based Strategy
    Uses partial pickups, baseline-aware decisions, and beta-adaptive parameters
    """
    # 1. Extract graph, alpha, beta from Problem instance
    graph = p.graph
    alpha = p.alpha
    beta = p.beta
    num_nodes = len(graph.nodes())
    
    # 2. Initialize remaining_gold dictionary from graph node attributes
    remaining_gold = {}
    for node in graph.nodes():
        remaining_gold[node] = graph.nodes[node]['gold']
    
    # 3. Precompute all-pairs shortest paths and distances using NetworkX
    all_paths = {}
    all_dists = {}
    for source in graph.nodes():
        all_paths[source] = nx.single_source_dijkstra_path(graph, source, weight='dist')
        all_dists[source] = nx.single_source_dijkstra_path_length(graph, source, weight='dist')
    
    # 4. Helper Functions
    def edge_cost(dist, carried_gold):
        """Calculate cost of traversing an edge with given distance and carried gold"""
        if carried_gold == 0:
            return dist
        return dist + (alpha * dist * carried_gold) ** beta
    
    def path_cost(node_path, carried_gold):
        """Calculate total cost of traversing a path with current carried weight"""
        if len(node_path) <= 1:
            return 0.0
        
        total_cost = 0.0
        for i in range(len(node_path) - 1):
            dist = all_dists[node_path[i]][node_path[i + 1]]
            total_cost += edge_cost(dist, carried_gold)
        return total_cost
    
    # Path construction state
    path = []
    current_position = 0
    carried_gold = 0.0
    
    def move_along(node_path):
        """Append intermediate nodes with 0 gold pickup"""
        nonlocal current_position
        for i in range(1, len(node_path)):
            city = node_path[i]
            path.append((city, 0))
            current_position = city
    
    def go_to_base():
        """Return to base, append (0, 0), reset carried weight"""
        nonlocal current_position, carried_gold
        if current_position != 0:
            base_path = all_paths[current_position][0]
            move_along(base_path)
        carried_gold = 0.0
    
    # 5. Optimal Load Cap Calculation
    def calculate_optimal_load_cap(distance_from_base, beta_val, alpha_val):
        """Calculate optimal load capacity based on distance and parameters"""
        if beta_val <= 1.0:
            return float('inf')  # Take all gold
        else:
            denominator = (beta_val - 1) * alpha_val * beta_val * (distance_from_base ** (beta_val - 1))
            if denominator <= 0:
                return float('inf')
            w_star = (2.0 / denominator) ** (1.0 / beta_val)
            return max(1.0, w_star)
    
    # 6. Beta-Adaptive Parameters
    max_gold = max(remaining_gold[i] for i in remaining_gold if i != 0) if num_nodes > 1 else 0
    
    if beta >= 1.5:
        max_weight_per_trip = max(200.0, max_gold * 1.2)
        heavy_gold_penalty_multiplier = 0.02
    elif beta >= 1.2:
        max_weight_per_trip = max(300.0, max_gold * 1.5)
        heavy_gold_penalty_multiplier = 0.015
    else:
        max_weight_per_trip = max(500.0, max_gold * 2.0)
        heavy_gold_penalty_multiplier = 0.01
    
    # 7. Candidate Filtering (K=6)
    def filter_candidates(current_pos, remaining_gold_dict):
        """Filter candidates using K-nearest (K=6) and radius rules"""
        K = 6
        candidates = set()
        
        # Get cities with remaining gold
        cities_with_gold = [c for c in remaining_gold_dict if c != 0 and remaining_gold_dict[c] > 0]
        
        if not cities_with_gold:
            return []
        
        # K-Nearest Rule: 6 closest cities to current position
        distances_from_current = [(c, all_dists[current_pos][c]) for c in cities_with_gold]
        distances_from_current.sort(key=lambda x: x[1])
        k_nearest = [c for c, _ in distances_from_current[:K]]
        candidates.update(k_nearest)
        
        # Radius Rule: Cities where dist(current, city) <= 0.8 * dist(base, city)
        for city in cities_with_gold:
            dist_current_to_city = all_dists[current_pos][city]
            dist_base_to_city = all_dists[0][city]
            if dist_current_to_city <= 0.8 * dist_base_to_city:
                candidates.add(city)
        
        return list(candidates)
    
    # 8. Main Trip Loop
    while any(remaining_gold[c] > 0 for c in remaining_gold if c != 0):
        # Start at base
        if current_position != 0:
            go_to_base()
        
        carried_gold = 0.0
        collections_in_trip = 0
        
        # Build trip with baseline-aware decisions
        while True:
            candidates = filter_candidates(current_position, remaining_gold)
            
            if not candidates:
                break
            
            best_city = None
            best_score = float('inf')
            best_delta = float('inf')
            best_take_amount = 0
            
            for city in candidates:
                gold_at_city = remaining_gold[city]
                if gold_at_city <= 0:
                    continue
                
                # Calculate optimal pickup amount
                dist_to_base = all_dists[city][0]
                optimal_load_cap = calculate_optimal_load_cap(dist_to_base, beta, alpha)
                take_amount = min(gold_at_city, max(1.0, optimal_load_cap))
                
                # Check if adding this would exceed max weight per trip
                if carried_gold + take_amount > max_weight_per_trip:
                    take_amount = max(0, max_weight_per_trip - carried_gold)
                    if take_amount < 1.0:
                        continue
                
                # Calculate Option A (Baseline): return now, separate trip later
                path_to_base_from_current = all_paths[current_position][0]
                cost_return_now = path_cost(path_to_base_from_current, carried_gold)
                
                path_base_to_city = all_paths[0][city]
                cost_base_to_city = path_cost(path_base_to_city, 0)
                
                path_city_to_base = all_paths[city][0]
                cost_city_to_base = path_cost(path_city_to_base, take_amount)
                
                option_a = cost_return_now + cost_base_to_city + cost_city_to_base
                
                # Calculate Option B (Chain now): visit city now with current load
                path_current_to_city = all_paths[current_position][city]
                cost_to_city = path_cost(path_current_to_city, carried_gold)
                
                path_city_to_base_after = all_paths[city][0]
                cost_return_from_city = path_cost(path_city_to_base_after, carried_gold + take_amount)
                
                option_b = cost_to_city + cost_return_from_city
                
                # Calculate delta and score
                delta = option_b - option_a
                penalty = heavy_gold_penalty_multiplier * gold_at_city * dist_to_base
                score = delta + penalty
                
                if score < best_score:
                    best_score = score
                    best_delta = delta
                    best_city = city
                    best_take_amount = take_amount
            
            # Decision logic
            if best_city is not None and best_delta < 0:
                # Move to city and pickup gold
                city_path = all_paths[current_position][best_city]
                
                # Move along path (intermediate nodes)
                if len(city_path) > 1:
                    for i in range(1, len(city_path) - 1):
                        path.append((city_path[i], 0))
                
                # Pickup gold at destination
                path.append((best_city, best_take_amount))
                current_position = best_city
                carried_gold += best_take_amount
                remaining_gold[best_city] -= best_take_amount
                collections_in_trip += 1
                
            elif current_position == 0 and collections_in_trip == 0:
                # Force pickup from nearest city (progress guarantee)
                if candidates:
                    nearest_city = min(candidates, key=lambda c: all_dists[0][c])
                    gold_at_nearest = remaining_gold[nearest_city]
                    
                    dist_to_base = all_dists[nearest_city][0]
                    optimal_load_cap = calculate_optimal_load_cap(dist_to_base, beta, alpha)
                    take_amount = min(gold_at_nearest, max(1.0, optimal_load_cap))
                    
                    city_path = all_paths[current_position][nearest_city]
                    
                    # Move along path
                    if len(city_path) > 1:
                        for i in range(1, len(city_path) - 1):
                            path.append((city_path[i], 0))
                    
                    # Pickup gold
                    path.append((nearest_city, take_amount))
                    current_position = nearest_city
                    carried_gold += take_amount
                    remaining_gold[nearest_city] -= take_amount
                    collections_in_trip += 1
                else:
                    break
            else:
                # End trip, return to base
                break
    
    # 9. Final return to base
    if current_position != 0 or (path and path[-1][0] != 0):
        go_to_base()
    
    # Ensure path ends with (0, 0)
    if not path or path[-1] != (0, 0):
        path.append((0, 0))
    
    # Ensure path starts with (0, 0)
    if not path or path[0] != (0, 0):
        path.insert(0, (0, 0))
    
    return path