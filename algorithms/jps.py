import numpy as np
import heapq
import time
from typing import List, Tuple, Optional, Dict, Any, Set
from .a_star import Node


class JPS:
    """Jump Point Search 算法实现"""

    def __init__(self, heuristic_type: str = 'manhattan'):
        self.heuristic_type = heuristic_type
        self.stats = {
            'nodes_expanded': 0,
            'path_length': 0,
            'execution_time': 0.0,
            'jump_points_found': 0,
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

    def is_walkable(self, pos: Tuple[int, int], grid: np.ndarray) -> bool:
        """检查位置是否可通过"""
        x, y = pos
        height, width = grid.shape
        return (0 <= x < width and 0 <= y < height and
                grid[y, x] == 0)  # 0表示可通过

    def has_forced_neighbor(self, x: int, y: int, dx: int, dy: int,
                            grid: np.ndarray) -> bool:
        """检查是否存在强制邻居"""
        if dx != 0 and dy != 0:  # 对角线移动
            # 检查垂直和水平方向的强制邻居
            if (not self.is_walkable((x - dx, y), grid) and
                    self.is_walkable((x - dx, y + dy), grid)):
                return True
            if (not self.is_walkable((x, y - dy), grid) and
                    self.is_walkable((x + dx, y - dy), grid)):
                return True
        else:  # 直线移动
            if dx != 0:  # 水平移动
                if (not self.is_walkable((x, y + 1), grid) and
                        self.is_walkable((x + dx, y + 1), grid)):
                    return True
                if (not self.is_walkable((x, y - 1), grid) and
                        self.is_walkable((x + dx, y - 1), grid)):
                    return True
            else:  # 垂直移动 (dy != 0)
                if (not self.is_walkable((x + 1, y), grid) and
                        self.is_walkable((x + 1, y + dy), grid)):
                    return True
                if (not self.is_walkable((x - 1, y), grid) and
                        self.is_walkable((x - 1, y + dy), grid)):
                    return True
        return False

    def jump(self, x: int, y: int, dx: int, dy: int, goal: Tuple[int, int],
             grid: np.ndarray) -> Optional[Tuple[int, int]]:
        """沿着方向(dx,dy)跳跃，直到找到跳跃点或障碍物（迭代版本）"""
        nx, ny = x + dx, y + dy

        while True:
            # 检查是否超出边界或是障碍物
            if not self.is_walkable((nx, ny), grid):
                return None

            # 如果到达目标，立即返回
            if (nx, ny) == goal:
                return (nx, ny)

            # 检查强制邻居
            if self.has_forced_neighbor(nx, ny, dx, dy, grid):
                return (nx, ny)

            # 对角线移动时需要同时检查直线方向
            if dx != 0 and dy != 0:
                # 检查水平方向
                if self.jump(nx, ny, dx, 0, goal, grid) is not None:
                    return (nx, ny)
                # 检查垂直方向
                if self.jump(nx, ny, 0, dy, goal, grid) is not None:
                    return (nx, ny)

            # 移动到下一个位置
            nx += dx
            ny += dy

        return None

    def get_neighbor_directions(self, node: Node) -> List[Tuple[int, int]]:
        """获取邻居方向（修剪不必要的方向）"""
        directions = []

        if node.parent is None:
            # 起点，尝试所有8个方向
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1),
                          (-1, -1), (-1, 1), (1, -1), (1, 1)]
        else:
            # 有父节点，计算自然邻居和强制邻居方向
            px, py = node.parent.x, node.parent.y
            dx, dy = node.x - px, node.y - py

            # 标准化方向
            if dx != 0: dx = dx // abs(dx)
            if dy != 0: dy = dy // abs(dy)

            if dx != 0 and dy != 0:  # 对角线移动
                directions = [(dx, dy), (dx, 0), (0, dy)]
            else:  # 直线移动
                if dx != 0:
                    directions = [(dx, 0), (dx, 1), (dx, -1)]
                else:
                    directions = [(0, dy), (1, dy), (-1, dy)]

        return directions

    def get_successors(self, node: Node, goal: Tuple[int, int],
                       grid: np.ndarray) -> List[Node]:
        """获取当前节点的所有跳跃点后继"""
        successors = []
        directions = self.get_neighbor_directions(node)

        for dx, dy in directions:
            jump_point = self.jump(node.x, node.y, dx, dy, goal, grid)
            if jump_point:
                jx, jy = jump_point
                # 计算移动代价
                move_cost = np.sqrt((jx - node.x) ** 2 + (jy - node.y) ** 2)
                g_cost = node.g + move_cost
                h_cost = self.heuristic((jx, jy), goal)
                successors.append(Node(jx, jy, g_cost, h_cost, node))
                self.stats['jump_points_found'] += 1

        return successors

    def find_path(self, grid: np.ndarray, start: Tuple[int, int],
                  goal: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
        """JPS主算法"""
        start_time = time.time()

        # 重置统计信息
        self.stats = {
            'nodes_expanded': 0,
            'path_length': 0,
            'execution_time': 0.0,
            'jump_points_found': 0,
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

            # 获取跳跃点后继
            successors = self.get_successors(current, goal, grid)
            for successor in successors:
                if (successor.x, successor.y) in closed_set:
                    continue

                # 如果找到更好的路径
                if (successor.x, successor.y) not in g_scores or successor.g < g_scores[(successor.x, successor.y)]:
                    g_scores[(successor.x, successor.y)] = successor.g
                    heapq.heappush(open_list, successor)

        self.stats['execution_time'] = time.time() - start_time
        return None

    def reconstruct_path(self, node: Node) -> List[Tuple[int, int]]:
        """从终点重建路径"""
        path = []
        current = node

        # 首先收集所有跳跃点
        jump_points = []
        while current:
            jump_points.append(current)
            current = current.parent

        # 反转得到从起点到终点的跳跃点序列
        jump_points = jump_points[::-1]

        # 在跳跃点之间插入直线路径
        for i in range(len(jump_points) - 1):
            start = jump_points[i]
            end = jump_points[i + 1]

            # 添加起点
            path.append((start.x, start.y))

            # 插入直线路径上的点
            dx, dy = end.x - start.x, end.y - start.y
            steps = max(abs(dx), abs(dy))

            if steps > 1:
                dx_norm = dx / steps if steps > 0 else 0
                dy_norm = dy / steps if steps > 0 else 0

                for step in range(1, steps):
                    inter_x = int(start.x + step * dx_norm)
                    inter_y = int(start.y + step * dy_norm)
                    path.append((inter_x, inter_y))

        # 添加终点
        if jump_points:
            path.append((jump_points[-1].x, jump_points[-1].y))

        return path


if __name__ == "__main__":
    # 简单测试
    grid = np.zeros((10, 10))
    jps = JPS()
    path = jps.find_path(grid, (0, 0), (9, 9))
    print(f"找到路径: {path is not None}")
    print(f"统计信息: {jps.stats}")