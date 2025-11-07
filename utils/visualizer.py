import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Tuple, Any
import os


def visualize_comparison(grid: np.ndarray, start: Tuple[int, int], goal: Tuple[int, int],
                         results: Dict[str, Any], save_path: str = None):
    """可视化算法比较结果"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    axes = axes.ravel()

    # 绘制地图和路径
    ax1 = axes[0]
    ax1.imshow(grid, cmap='binary', origin='lower')
    ax1.plot(start[0], start[1], 'go', markersize=10, label='Start')
    ax1.plot(goal[0], goal[1], 'ro', markersize=10, label='Goal')

    # 绘制各算法的路径
    for algo_name, result in results.items():
        path = result['path']
        color = result.get('color', 'blue')
        if path:
            path_array = np.array(path)
            ax1.plot(path_array[:, 0], path_array[:, 1], '-', color=color, linewidth=2, label=algo_name)

    ax1.set_title('Path Planning Results')
    ax1.legend()
    ax1.grid(True)

    # 绘制搜索空间
    ax2 = axes[1]
    ax2.imshow(grid, cmap='binary', origin='lower')
    ax2.plot(start[0], start[1], 'go', markersize=10, label='Start')
    ax2.plot(goal[0], goal[1], 'ro', markersize=10, label='Goal')

    for algo_name, result in results.items():
        search_space = result['stats'].get('search_space', set())
        color = result.get('color', 'blue')
        if search_space:
            search_array = np.array(list(search_space))
            ax2.scatter(search_array[:, 0], search_array[:, 1], color=color, s=1, alpha=0.6,
                        label=f'{algo_name} Search')

    ax2.set_title('Search Space Comparison')
    ax2.legend()
    ax2.grid(True)

    # 绘制性能指标柱状图
    ax3 = axes[2]
    algorithms = list(results.keys())
    nodes_expanded = [results[algo]['stats']['nodes_expanded'] for algo in algorithms]
    execution_times = [results[algo]['stats']['execution_time'] for algo in algorithms]

    x = np.arange(len(algorithms))
    width = 0.35

    bars1 = ax3.bar(x - width / 2, nodes_expanded, width, label='Nodes Expanded', alpha=0.8)
    ax3_twin = ax3.twinx()
    bars2 = ax3_twin.bar(x + width / 2, execution_times, width, label='Execution Time (s)', color='orange', alpha=0.8)

    ax3.set_xlabel('Algorithms')
    ax3.set_ylabel('Nodes Expanded')
    ax3_twin.set_ylabel('Execution Time (s)')
    ax3.set_title('Performance Metrics')
    ax3.set_xticks(x)
    ax3.set_xticklabels(algorithms)

    # 合并图例
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

    # 绘制路径长度和成功状态
    ax4 = axes[3]
    path_lengths = [results[algo]['stats'].get('path_length', 0) for algo in algorithms]
    success = [results[algo]['path'] is not None for algo in algorithms]

    bars = ax4.bar(x, path_lengths, color=['green' if s else 'red' for s in success], alpha=0.8)
    ax4.set_xlabel('Algorithms')
    ax4.set_ylabel('Path Length')
    ax4.set_title('Path Length and Success Status')
    ax4.set_xticks(x)
    ax4.set_xticklabels(algorithms)

    # 在柱子上添加标签
    for i, bar in enumerate(bars):
        height = bar.get_height()
        status = 'Success' if success[i] else 'Failed'
        ax4.text(bar.get_x() + bar.get_width() / 2., height, f'{height}\n{status}',
                 ha='center', va='bottom', fontsize=10)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"可视化结果已保存到: {save_path}")
    else:
        plt.show()


def plot_performance_comparison(analysis: Dict, save_dir: str = 'results/figures'):
    """绘制性能对比图表"""
    os.makedirs(save_dir, exist_ok=True)

    # 提取数据
    map_sizes = list(analysis.keys())
    map_types = list(analysis[map_sizes[0]].keys())
    algorithms = list(analysis[map_sizes[0]][map_types[0]].keys())

    # 为每个指标创建图表
    metrics = ['avg_nodes_expanded', 'avg_execution_time', 'success_rate', 'avg_path_length']
    metric_names = ['Average Nodes Expanded', 'Average Execution Time (s)', 'Success Rate', 'Average Path Length']

    for metric, metric_name in zip(metrics, metric_names):
        plt.figure(figsize=(12, 8))

        for i, map_type in enumerate(map_types):
            plt.subplot(2, 2, i + 1)

            for algo in algorithms:
                values = []
                sizes_display = []
                for map_size in map_sizes:
                    if map_type in analysis[map_size] and algo in analysis[map_size][map_type]:
                        values.append(analysis[map_size][map_type][algo].get(metric, 0))
                        sizes_display.append(map_size)

                if values:  # 确保有数据
                    plt.plot(range(len(sizes_display)), values, 'o-', label=algo, linewidth=2, markersize=8)

            plt.xlabel('Map Size')
            plt.ylabel(metric_name)
            plt.title(f'{map_type.capitalize()} Map')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.xticks(range(len(sizes_display)), sizes_display)

        plt.tight_layout()
        save_path = os.path.join(save_dir, f'{metric}_comparison.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"已保存: {save_path}")

if __name__ == "__main__":
    # 测试可视化
    grid = np.zeros((20, 20))
    start = (2, 2)
    goal = (18, 18)

    # 模拟结果
    results = {
        'A*': {
            'path': [(2, 2), (5, 5), (10, 10), (15, 15), (18, 18)],
            'stats': {
                'nodes_expanded': 150,
                'execution_time': 0.05,
                'path_length': 5,
                'search_space': set([(x, y) for x in range(20) for y in range(20)])
            },
            'color': 'red'
        },
        'JPS': {
            'path': [(2, 2), (18, 18)],
            'stats': {
                'nodes_expanded': 50,
                'execution_time': 0.01,
                'path_length': 2,
                'search_space': set([(2, 2), (5, 5), (10, 10), (15, 15), (18, 18)])
            },
            'color': 'blue'
        }
    }

    visualize_comparison(grid, start, goal, results, 'test_visualization.png')