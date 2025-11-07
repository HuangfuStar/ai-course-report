import numpy as np
from scipy import ndimage
from typing import Tuple


def generate_random_map(width: int, height: int, obstacle_ratio: float = 0.2) -> np.ndarray:
    """生成随机障碍物地图"""
    grid = np.random.random((height, width))
    grid = (grid < obstacle_ratio).astype(np.int32)

    # 使用形态学操作去除孤立的障碍物和空洞
    structure = np.ones((3, 3), dtype=np.int32)
    grid = ndimage.binary_opening(grid, structure=structure).astype(np.int32)
    grid = ndimage.binary_closing(grid, structure=structure).astype(np.int32)

    return grid


def generate_maze(width: int, height: int, complexity: float = 0.75, density: float = 0.75) -> np.ndarray:
    """使用深度优先搜索生成迷宫"""
    # 确保尺寸为奇数
    width = width // 2 * 2 + 1
    height = height // 2 * 2 + 1

    # 初始化全为墙
    grid = np.ones((height, width), dtype=np.int32)

    # 设置起点和终点为可通过
    grid[1, 1] = 0
    grid[height - 2, width - 2] = 0

    # 递归分割算法生成迷宫
    def carve(x, y):
        grid[y, x] = 0
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        np.random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and grid[ny, nx] == 1:
                grid[y + dy // 2, x + dx // 2] = 0  # 打通墙壁
                carve(nx, ny)

    carve(1, 1)
    return grid


def generate_room_map(width: int, height: int, room_size: int = 10) -> np.ndarray:
    """生成包含房间和走廊的地图"""
    grid = np.ones((height, width), dtype=np.int32)

    # 创建房间
    for y in range(room_size // 2, height, room_size):
        for x in range(room_size // 2, width, room_size):
            room_w = min(room_size // 2, width - x)
            room_h = min(room_size // 2, height - y)
            grid[y:y + room_h, x:x + room_w] = 0

    # 创建走廊
    for y in range(room_size // 2, height, room_size):
        grid[y, :] = 0
    for x in range(room_size // 2, width, room_size):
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