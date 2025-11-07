import unittest
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms.a_star import AStar


class TestAStar(unittest.TestCase):

    def setUp(self):
        self.astar = AStar()

    def test_empty_map(self):
        """测试空地图"""
        grid = np.zeros((10, 10))
        start = (0, 0)
        goal = (9, 9)

        path = self.astar.find_path(grid, start, goal)

        self.assertIsNotNone(path, "在空地图上应该找到路径")
        self.assertEqual(path[0], start, "路径起点应该匹配")
        self.assertEqual(path[-1], goal, "路径终点应该匹配")
        self.assertGreater(len(path), 0, "路径长度应该大于0")

    def test_obstacle_map(self):
        """测试有障碍物的地图"""
        grid = np.zeros((10, 10))
        # 添加一道墙
        grid[5, :] = 1

        start = (0, 0)
        goal = (9, 9)

        path = self.astar.find_path(grid, start, goal)

        self.assertIsNotNone(path, "应该找到绕开障碍物的路径")
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

    def test_unreachable_goal(self):
        """测试无法到达目标的情况"""
        grid = np.ones((10, 10))  # 全部是障碍物
        grid[0, 0] = 0  # 起点可通过
        grid[9, 9] = 0  # 终点可通过，但被隔离

        start = (0, 0)
        goal = (9, 9)

        path = self.astar.find_path(grid, start, goal)

        self.assertIsNone(path, "在无法到达的情况下应该返回None")

    def test_heuristic_functions(self):
        """测试不同的启发式函数"""
        start = (0, 0)
        goal = (3, 4)

        # 曼哈顿距离
        self.astar.heuristic_type = 'manhattan'
        h_manhattan = self.astar.heuristic(start, goal)
        self.assertEqual(h_manhattan, 7)

        # 欧几里得距离
        self.astar.heuristic_type = 'euclidean'
        h_euclidean = self.astar.heuristic(start, goal)
        self.assertAlmostEqual(h_euclidean, 5.0, places=1)

        # 切比雪夫距离
        self.astar.heuristic_type = 'chebyshev'
        h_chebyshev = self.astar.heuristic(start, goal)
        self.assertEqual(h_chebyshev, 4)

    def test_start_equals_goal(self):
        """测试起点等于终点的情况"""
        grid = np.zeros((10, 10))
        start = goal = (5, 5)

        path = self.astar.find_path(grid, start, goal)

        self.assertIsNotNone(path, "起点等于终点时应该返回有效路径")
        self.assertEqual(len(path), 1, "路径应该只包含一个点")
        self.assertEqual(path[0], start)


if __name__ == '__main__':
    unittest.main()