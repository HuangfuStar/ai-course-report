
import numpy as np
from scipy import ndimage


def generate_random_map(width: int, height: int, obstacle_ratio: float = 0.2) -> np.ndarray:
    """生成随机障碍物地图"""
    grid = np.random.random((height, width))
    return (grid < obstacle_ratio).astype(np.int32)


def generate_maze(width: int, height: int) -> np.ndarray:
    """使用深度优先搜索生成迷宫"""
    # 确保尺寸为奇数
    width = width // 2 * 2 + 1
    height = height // 2 * 2 + 1

    # 初始化全为墙
    maze = np.ones((height, width), dtype=np.int32)

    def carve(x, y):
        maze[y, x] = 0
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        np.random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and maze[ny, nx] == 1:
                maze[y + dy // 2, x + dx // 2] = 0  # 打通墙壁
                carve(nx, ny)

    # 从随机奇数位置开始
    start_x, start_y = 1, 1
    carve(start_x, start_y)

    # 设置入口和出口
    maze[1, 0] = 0
    maze[height - 2, width - 1] = 0

    return maze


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

