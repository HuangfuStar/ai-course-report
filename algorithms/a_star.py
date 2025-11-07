import numpy as np
import heapq
import time
from typing import List, Tuple, Optional, Dict, Any


class Node:
    """表示搜索过程中的一个节点"""
    __slots__ = ('x', 'y', 'g', 'h', 'parent')

    def __init__(self, x: int, y: int, g: float = 0, h: float = 0, parent: Optional['Node'] = None):
        self.x = x
        self.y = y
        self.g = g  # 从起点到当前节点的实际代价
        self.h = h  # 到终点的启发式估计代价
        self.parent = parent

    @property
    def f(self) -> float:
        return self.g + self.h

    def __lt__(self, other: 'Node') -> bool:
        return self.f < other.f or (self.f == other.f and self.h < other.h)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return False
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"Node({self.x}, {self.y}, g={self.g:.1f}, h={self.h:.1f})"


class AStar:
    """A*路径规划算法实现"""

    def __init__(self, heuristic_type: str = 'manhattan'):
        self.heuristic_type = heuristic_type
        self.stats = {
            'nodes_expanded': 0,
            'path_length': 0,
            'execution_time': 0.0,
            'search_space': set()
        }

    def heuristic(self, a: Tuple[int, int], b: Tuple[int, int]) -> float:
        """启发式函数"""
        dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
        if self.heuristic_type == 'manhattan':
            return dx + dy
        elif self.heuristic_type == 'euclidean':
            return np.sqrt(dx ** 2 + dy ** 2)
        elif self.heuristic_type == 'chebyshev':
            return max(dx, dy)
        else:
            return dx + dy

    def get_neighbors(self, node: Node, grid: np.ndarray) -> List[Tuple[int, int]]:
        """获取可通过的邻居节点（8方向）"""
        neighbors = []
        x, y = node.x, node.y
        height, width = grid.shape

        # 8方向移动
        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),  # 上下左右
            (-1, -1), (-1, 1), (1, -1), (1, 1)  # 对角线
        ]

        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            # 检查边界
            if not (0 <= nx < width and 0 <= ny < height):
                continue

            # 检查是否可通过
            if grid[ny, nx] == 1:  # 1表示障碍物
                continue

            # 对于对角线移动，检查是否被阻挡
            if abs(dx) == 1 and abs(dy) == 1:
                # 如果两个相邻的直线方向都被阻挡，则不能对角线移动
                if grid[y, x + dx] == 1 and grid[y + dy, x] == 1:
                    continue

            neighbors.append((nx, ny))

        return neighbors

    def reconstruct_path(self, node: Node) -> List[Tuple[int, int]]:
        """从终点重建路径"""
        path = []
        current = node
        while current:
            path.append((current.x, current.y))
            current = current.parent
        return path[::-1]  # 反转得到从起点到终点的路径

    def find_path(self, grid: np.ndarray, start: Tuple[int, int],
                  goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """寻找从起点到终点的路径"""
        start_time = time.time()

        # 重置统计信息
        self.stats = {
            'nodes_expanded': 0,
            'path_length': 0,
            'execution_time': 0.0,
            'search_space': set()
        }

        open_list = []
        closed_set = set()

        start_node = Node(start[0], start[1], 0, self.heuristic(start, goal))
        heapq.heappush(open_list, start_node)

        # 记录每个位置的最佳代价
        g_scores = {start: 0}

        while open_list:
            current = heapq.heappop(open_list)

            if (current.x, current.y) in closed_set:
                continue

            closed_set.add((current.x, current.y))
            self.stats['search_space'].add((current.x, current.y))
            self.stats['nodes_expanded'] += 1

            # 检查是否到达目标
            if current.x == goal[0] and current.y == goal[1]:
                path = self.reconstruct_path(current)
                self.stats['path_length'] = len(path)
                self.stats['execution_time'] = time.time() - start_time
                return path

            # 探索邻居
            for neighbor_pos in self.get_neighbors(current, grid):
                nx, ny = neighbor_pos

                if (nx, ny) in closed_set:
                    continue

                # 计算移动代价
                move_cost = 1.0 if abs(nx - current.x) + abs(ny - current.y) == 1 else 1.414
                tentative_g = current.g + move_cost

                # 如果找到更好的路径
                if (nx, ny) not in g_scores or tentative_g < g_scores[(nx, ny)]:
                    g_scores[(nx, ny)] = tentative_g
                    h_cost = self.heuristic((nx, ny), goal)
                    neighbor_node = Node(nx, ny, tentative_g, h_cost, current)
                    heapq.heappush(open_list, neighbor_node)

        self.stats['execution_time'] = time.time() - start_time
        return None


if __name__ == "__main__":
    # 简单测试
    grid = np.zeros((10, 10))
    astar = AStar()
    path = astar.find_path(grid, (0, 0), (9, 9))
    print(f"找到路径: {path is not None}")
    print(f"统计信息: {astar.stats}")