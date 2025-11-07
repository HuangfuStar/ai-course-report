import unittest
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms.jps import JPS


class TestJPS(unittest.TestCase):

    def setUp(self):
        self.jps = JPS()

    def test_empty_map(self):
        """测试空地图"""
        grid = np.zeros((10, 10))
        start = (0, 0)
        goal = (9, 9)

        path = self.jps.find_path(grid, start, goal)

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

        path = self.jps.find_path(grid, start, goal)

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

        path = self.jps.find_path(grid, start, goal)

        self.assertIsNone(path, "在无法到达的情况下应该返回None")

    def test_heuristic_functions(self):
        """测试不同的启发式函数"""
        start = (0, 0)
        goal = (3, 4)

        # 曼哈顿距离
        self.jps.heuristic_type = 'manhattan'
        h_manhattan = self.jps.heuristic(start, goal)
        self.assertEqual(h_manhattan, 7)

        # 欧几里得距离
        self.jps.heuristic_type = 'euclidean'
        h_euclidean = self.jps.heuristic(start, goal)
        self.assertAlmostEqual(h_euclidean, 5.0, places=1)

        # 切比雪夫距离
        self.jps.heuristic_type = 'chebyshev'
        h_chebyshev = self.jps.heuristic(start, goal)
        self.assertEqual(h_chebyshev, 4)

    def test_start_equals_goal(self):
        """测试起点等于终点的情况"""
        grid = np.zeros((10, 10))
        start = goal = (5, 5)

        path = self.jps.find_path(grid, start, goal)

        self.assertIsNotNone(path, "起点等于终点时应该返回有效路径")
        self.assertEqual(len(path), 1, "路径应该只包含一个点")
        self.assertEqual(path[0], start)

    def test_forced_neighbor_detection(self):
        """测试强制邻居检测"""
        grid = np.zeros((5, 5))
        # 创建一个L型障碍物
        grid[1, 1] = 1
        grid[1, 2] = 1
        grid[2, 1] = 1

        # 在(2,2)位置应该检测到强制邻居
        x, y = 2, 2
        dx, dy = 1, 1  # 对角线方向

        has_forced = self.jps.has_forced_neighbor(x, y, dx, dy, grid)
        self.assertTrue(has_forced, "应该检测到强制邻居")


if __name__ == '__main__':
    unittest.main()