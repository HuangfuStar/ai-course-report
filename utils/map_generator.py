import numpy as np
from scipy import ndimage
from typing import Tuple
import random
from collections import deque


def generate_random_map(width: int, height: int, obstacle_ratio: float = 0.2) -> np.ndarray:
    """生成随机障碍物地图"""
    grid = np.random.random((height, width))
    grid = (grid < obstacle_ratio).astype(np.int32)

    # 使用形态学操作去除孤立的障碍物和空洞
    structure = np.ones((3, 3), dtype=np.int32)
    grid = ndimage.binary_opening(grid, structure=structure).astype(np.int32)
    grid = ndimage.binary_closing(grid, structure=structure).astype(np.int32)

    return grid


def generate_maze(width: int, height: int) -> np.ndarray:
    """使用迭代深度优先搜索生成迷宫（避免递归深度问题）"""
    # 确保尺寸为奇数
    width = width // 2 * 2 + 1
    height = height // 2 * 2 + 1

    # 初始化全为墙
    grid = np.ones((height, width), dtype=np.int32)

    # 使用栈而不是递归
    stack = []

    # 起始位置
    start_x, start_y = 1, 1
    grid[start_y, start_x] = 0
    stack.append((start_x, start_y))

    # 定义四个方向（上下左右，每次移动2格）
    directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]

    while stack:
        current_x, current_y = stack[-1]

        # 查找未访问的邻居
        unvisited_neighbors = []
        for dx, dy in directions:
            nx, ny = current_x + dx, current_y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny, nx] == 1:
                # 检查邻居的邻居是否未被访问（确保我们跳过一堵墙）
                nnx, nny = nx + dx, ny + dy
                if 0 <= nnx < width and 0 <= nny < height and grid[nny, nnx] == 1:
                    unvisited_neighbors.append((dx, dy, nx, ny))

        if unvisited_neighbors:
            # 随机选择一个未访问的邻居
            dx, dy, nx, ny = random.choice(unvisited_neighbors)
            # 打通墙壁
            grid[ny, nx] = 0
            # 移动到新位置
            new_x, new_y = current_x + 2 * dx, current_y + 2 * dy
            grid[new_y, new_x] = 0
            stack.append((new_x, new_y))
        else:
            # 回溯
            stack.pop()

    # 设置入口和出口
    grid[1, 0] = 0
    grid[height - 2, width - 1] = 0

    return grid


def generate_room_map(width: int, height: int, room_size: int = 10) -> np.ndarray:
    """生成包含房间和走廊的地图"""
    grid = np.ones((height, width), dtype=np.int32)

    # 创建房间
    for y in range(room_size // 2, height, room_size):
        for x in range(room_size // 2, width, room_size):
            room_w = min(room_size // 2, width - x)
            room_h = min(room_size // 2, height - y)
            if room_w > 1 and room_h > 1:  # 确保房间至少2x2
                grid[y:y + room_h, x:x + room_w] = 0

    # 创建走廊
    for y in range(room_size // 2, height, room_size):
        if y < height:
            grid[y, :] = 0
    for x in range(room_size // 2, width, room_size):
        if x < width:
            grid[:, x] = 0

    return grid


if __name__ == "__main__":
    # 测试地图生成
    random_map = generate_random_map(20, 20)
    maze_map = generate_maze(20, 20)
    room_map = generate_room_map(20, 20)

    print("Random Map:")
    print(random_map)
    print("\nMaze Map:")
    print(maze_map)
    print("\nRoom Map:")
    print(room_map)