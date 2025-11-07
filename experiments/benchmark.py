import numpy as np
import matplotlib.pyplot as plt
import time
import json
import csv
from tqdm import tqdm
import os
import sys
from typing import Tuple, Dict, Any, List

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms.a_star import AStar
from algorithms.jps import JPS
from utils.map_generator import generate_random_map, generate_maze, generate_room_map
from utils.visualizer import plot_performance_comparison


class PathfindingBenchmark:
    """路径规划算法性能对比测试"""

    def __init__(self):
        self.algorithms = {
            'A*': AStar(),
            'JPS': JPS()
        }
        self.results = {}

    def run_single_experiment(self, grid: np.ndarray, start: Tuple[int, int],
                              goal: Tuple[int, int]) -> Dict[str, Any]:
        """运行单个实验"""
        experiment_results = {}

        for name, algorithm in self.algorithms.items():
            # 深拷贝网格，避免算法修改原网格
            grid_copy = grid.copy()

            try:
                path = algorithm.find_path(grid_copy, start, goal)
                success = path is not None

                experiment_results[name] = {
                    'success': success,
                    'path_length': len(path) if success else 0,
                    'nodes_expanded': algorithm.stats['nodes_expanded'],
                    'execution_time': algorithm.stats['execution_time'],
                    'path': path if success else [],
                    'search_space': algorithm.stats.get('search_space', set())
                }
            except Exception as e:
                print(f"算法 {name} 出错: {e}")
                experiment_results[name] = {
                    'success': False,
                    'path_length': 0,
                    'nodes_expanded': 0,
                    'execution_time': 0,
                    'path': [],
                    'search_space': set()
                }

        return experiment_results

    def run_benchmark(self, map_sizes: List[Tuple[int, int]] = [(50, 50)],
                      num_trials: int = 10):
        """运行完整的性能测试"""
        all_results = {}

        for map_size in map_sizes:
            print(f"\n测试地图尺寸: {map_size}")
            size_results = {}

            # 生成不同类型的测试地图
            map_types = {
                'random': generate_random_map(map_size[0], map_size[1], obstacle_ratio=0.2),
                'maze': generate_maze(map_size[0], map_size[1]),
                'rooms': generate_room_map(map_size[0], map_size[1], room_size=10)
            }

            for map_name, grid in map_types.items():
                print(f"  地图类型: {map_name}")
                map_results = []

                for trial in tqdm(range(num_trials)):
                    # 随机选择起点和终点
                    free_cells = np.argwhere(grid == 0)
                    if len(free_cells) < 2:
                        continue

                    start_idx, goal_idx = np.random.choice(len(free_cells), 2, replace=False)
                    start = tuple(free_cells[start_idx])
                    goal = tuple(free_cells[goal_idx])

                    # 确保起点终点有足够距离
                    if np.abs(start[0] - goal[0]) + np.abs(start[1] - goal[1]) < min(map_size) // 4:
                        continue

                    result = self.run_single_experiment(grid, start, goal)
                    map_results.append(result)

                size_results[map_name] = map_results

            all_results[f"{map_size[0]}x{map_size[1]}"] = size_results

        self.results = all_results
        self.save_results()
        return all_results

    def save_results(self):
        """保存结果到文件"""
        # 确保结果目录存在
        os.makedirs('results/data', exist_ok=True)

        # 保存原始数据
        with open('results/data/benchmark_results.json', 'w') as f:
            # 转换numpy类型为Python原生类型以便JSON序列化
            def convert_to_serializable(obj):
                if isinstance(obj, (np.integer, np.floating)):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, set):
                    return list(obj)
                elif isinstance(obj, dict):
                    return {k: convert_to_serializable(v) for k, v in obj.items()}
                elif isinstance(obj, list):
                    return [convert_to_serializable(item) for item in obj]
                else:
                    return obj

            json.dump(convert_to_serializable(self.results), f, indent=2)

        # 保存CSV格式的汇总数据
        self.save_summary_csv()

    def save_summary_csv(self):
        """保存CSV格式的汇总数据"""
        with open('results/data/performance_summary.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Map Size', 'Map Type', 'Algorithm', 'Trial',
                             'Success', 'Path Length', 'Nodes Expanded', 'Execution Time'])

            for map_size, size_data in self.results.items():
                for map_type, trials in size_data.items():
                    for trial_idx, trial in enumerate(trials):
                        for algo_name, algo_result in trial.items():
                            writer.writerow([
                                map_size,
                                map_type,
                                algo_name,
                                trial_idx + 1,
                                algo_result['success'],
                                algo_result['path_length'],
                                algo_result['nodes_expanded'],
                                algo_result['execution_time']
                            ])

    def generate_report(self):
        """生成性能报告和可视化图表"""
        if not self.results:
            print("请先运行性能测试")
            return

        # 分析数据
        analysis = {}
        for map_size, size_data in self.results.items():
            analysis[map_size] = {}
            for map_type, trials in size_data.items():
                analysis[map_size][map_type] = {}
                for algo_name in self.algorithms.keys():
                    algo_results = [trial[algo_name] for trial in trials if algo_name in trial]

                    if not algo_results:
                        continue

                    success_results = [r for r in algo_results if r['success']]

                    analysis[map_size][map_type][algo_name] = {
                        'success_rate': np.mean([r['success'] for r in algo_results]),
                        'avg_nodes_expanded': np.mean(
                            [r['nodes_expanded'] for r in success_results]) if success_results else 0,
                        'avg_execution_time': np.mean(
                            [r['execution_time'] for r in success_results]) if success_results else 0,
                        'avg_path_length': np.mean(
                            [r['path_length'] for r in success_results]) if success_results else 0,
                        'std_nodes_expanded': np.std(
                            [r['nodes_expanded'] for r in success_results]) if success_results else 0,
                        'std_execution_time': np.std(
                            [r['execution_time'] for r in success_results]) if success_results else 0
                    }

        # 生成可视化图表
        plot_performance_comparison(analysis)

        # 生成LaTeX表格
        self.generate_latex_tables(analysis)

        return analysis

    def generate_latex_tables(self, analysis: Dict):
        """生成LaTeX格式的表格"""
        os.makedirs('results/data', exist_ok=True)

        # 主要性能指标表格
        with open('results/data/performance_table.tex', 'w') as f:
            f.write("\\\\begin{tabular}{|c|c|c|c|c|c|}\n")
            f.write("\\\\hline\n")
            f.write("Map Size & Map Type & Algorithm & Success Rate & Nodes Expanded & Time (s) \\\\\\\\\n")
            f.write("\\\\hline\n")

            for map_size in analysis.keys():
                for map_type in analysis[map_size].keys():
                    for algo_name in analysis[map_size][map_type].keys():
                        data = analysis[map_size][map_type][algo_name]
                        f.write(
                            f"{map_size} & {map_type} & {algo_name} & {data['success_rate']:.3f} & {data['avg_nodes_expanded']:.0f} & {data['avg_execution_time']:.4f} \\\\\\\\\n")

            f.write("\\\\hline\n")
            f.write("\\\\end{tabular}\n")

        print("LaTeX表格已保存到: results/data/performance_table.tex")

    def save_detailed_analysis(self, analysis: Dict):
        """保存详细分析结果"""
        os.makedirs('results/analysis', exist_ok=True)

        with open('results/analysis/detailed_analysis.json', 'w') as f:
            json.dump(analysis, f, indent=2)

        # 计算性能提升百分比
        improvement_analysis = {}
        for map_size, size_data in analysis.items():
            improvement_analysis[map_size] = {}
            for map_type, map_data in size_data.items():
                if 'A*' in map_data and 'JPS' in map_data:
                    astar_data = map_data['A*']
                    jps_data = map_data['JPS']

                    improvement_analysis[map_size][map_type] = {
                        'nodes_reduction': (astar_data['avg_nodes_expanded'] - jps_data['avg_nodes_expanded']) /
                                           astar_data['avg_nodes_expanded'] * 100,
                        'time_improvement': (astar_data['avg_execution_time'] - jps_data['avg_execution_time']) /
                                            astar_data['avg_execution_time'] * 100,
                        'success_rate_diff': jps_data['success_rate'] - astar_data['success_rate']
                    }

        with open('results/analysis/improvement_analysis.json', 'w') as f:
            json.dump(improvement_analysis, f, indent=2)


if __name__ == "__main__":
    benchmark = PathfindingBenchmark()

    # 运行小型测试
    print("开始小型性能测试...")
    results = benchmark.run_benchmark(
        map_sizes=[(20, 20), (30, 30)],
        num_trials=5
    )

    # 生成报告
    analysis = benchmark.generate_report()
    benchmark.save_detailed_analysis(analysis)

    print("测试完成!")