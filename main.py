#!/usr/bin/env python3
"""
路径规划算法演示主程序
支持A*和JPS算法的单次运行和可视化
"""

import argparse
import numpy as np
import matplotlib.pyplot as plt
from algorithms.a_star import AStar
from algorithms.jps import JPS
from utils.map_generator import generate_random_map, generate_maze, generate_room_map
from utils.visualizer import visualize_comparison


def main():
    parser = argparse.ArgumentParser(description='路径规划算法演示')
    parser.add_argument('--map', type=str, default='random',
                        choices=['random', 'maze', 'rooms'],
                        help='地图类型: random, maze, rooms')
    parser.add_argument('--size', type=int, nargs=2, default=[50, 50],
                        help='地图尺寸 宽度 高度')
    parser.add_argument('--start', type=int, nargs=2, default=[5, 5],
                        help='起点坐标 x y')
    parser.add_argument('--goal', type=int, nargs=2, default=[45, 45],
                        help='终点坐标 x y')
    parser.add_argument('--algorithm', type=str, default='both',
                        choices=['astar', 'jps', 'both'],
                        help='算法: astar, jps, both')
    parser.add_argument('--obstacle_ratio', type=float, default=0.2,
                        help='障碍物比例（仅随机地图有效）')

    args = parser.parse_args()

    # 生成地图
    width, height = args.size
    if args.map == 'random':
        grid = generate_random_map(width, height, args.obstacle_ratio)
    elif args.map == 'maze':
        grid = generate_maze(width, height)
    elif args.map == 'rooms':
        grid = generate_room_map(width, height)
    else:
        grid = generate_random_map(width, height, args.obstacle_ratio)

    start = tuple(args.start)
    goal = tuple(args.goal)

    # 验证起点终点
    if grid[start[1], start[0]] == 1:
        print(f"警告: 起点 {start} 在障碍物上，自动调整到最近的可通过位置")
        start = find_nearest_free_cell(grid, start)

    if grid[goal[1], goal[0]] == 1:
        print(f"警告: 终点 {goal} 在障碍物上，自动调整到最近的可通过位置")
        goal = find_nearest_free_cell(grid, goal)

    print(f"地图: {args.map} {width}x{height}")
    print(f"起点: {start}, 终点: {goal}")
    print(f"障碍物比例: {np.sum(grid) / (width * height):.2f}")

    # 运行算法
    results = {}

    if args.algorithm in ['astar', 'both']:
        print("\n运行 A* 算法...")
        astar = AStar()
        astar_path = astar.find_path(grid, start, goal)
        results['A*'] = {
            'path': astar_path,
            'stats': astar.stats.copy(),
            'color': 'red'
        }
        print_result("A*", astar_path, astar.stats)

    if args.algorithm in ['jps', 'both']:
        print("\n运行 JPS 算法...")
        jps = JPS()
        jps_path = jps.find_path(grid, start, goal)
        results['JPS'] = {
            'path': jps_path,
            'stats': jps.stats.copy(),
            'color': 'blue'
        }
        print_result("JPS", jps_path, jps.stats)

    # 可视化结果
    if results:
        visualize_comparison(grid, start, goal, results)
    else:
        print("没有运行任何算法，请检查参数")


def find_nearest_free_cell(grid, position):
    """找到最近的可通过单元格"""
    height, width = grid.shape
    x, y = position

    # 使用BFS寻找最近的可通过单元格
    from collections import deque
    queue = deque([(x, y)])
    visited = set([(x, y)])
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    while queue:
        cx, cy = queue.popleft()
        if grid[cy, cx] == 0:  # 找到可通过单元格
            return (cx, cy)

        for dx, dy in directions:
            nx, ny = cx + dx, cy + dy
            if (0 <= nx < width and 0 <= ny < height and
                    (nx, ny) not in visited):
                visited.add((nx, ny))
                queue.append((nx, ny))

    return position  # 如果没有找到，返回原位置


def print_result(name, path, stats):
    """打印算法结果"""
    if path:
        print(f"{name} 找到路径!")
        print(f"  路径长度: {len(path)}")
        print(f"  扩展节点数: {stats['nodes_expanded']}")
        print(f"  运行时间: {stats['execution_time']:.4f}秒")
    else:
        print(f"{name} 未找到路径")
        print(f"  扩展节点数: {stats['nodes_expanded']}")
        print(f"  运行时间: {stats['execution_time']:.4f}秒")


if __name__ == "__main__":
    main()