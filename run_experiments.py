#!/usr/bin/env python3
"""
一键运行所有实验的主脚本
生成完整的性能对比数据和图表
"""

import os
import sys
import traceback

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from experiments.benchmark import PathfindingBenchmark


def main():
    print("=" * 60)
    print("路径规划算法性能对比实验")
    print("=" * 60)

    try:
        # 创建结果目录
        os.makedirs('results/data', exist_ok=True)
        os.makedirs('results/figures', exist_ok=True)
        os.makedirs('results/analysis', exist_ok=True)

        # 初始化测试框架
        benchmark = PathfindingBenchmark()

        # 运行性能测试
        print("\n开始性能测试...")
        print("地图尺寸: [50x50, 100x100, 200x200]")
        print("地图类型: [空旷, 迷宫, 房间]")
        print("每种配置运行20次实验")

        results = benchmark.run_benchmark(
            map_sizes=[(50, 50), (100, 100), (200, 200)],
            num_trials=20
        )

        # 生成报告和图表
        print("\n生成性能报告和可视化图表...")
        analysis = benchmark.generate_report()

        # 保存详细分析结果
        benchmark.save_detailed_analysis(analysis)

        print("\n" + "=" * 60)
        print("实验完成!")
        print("结果保存在以下目录:")
        print("  - results/data/: 原始数据和汇总表格")
        print("  - results/figures/: 可视化图表")
        print("  - results/analysis/: 详细分析报告")
        print("=" * 60)

    except Exception as e:
        print(f"\n实验过程中出现错误: {e}")
        print("错误详情:")
        traceback.print_exc()
        print("\n部分结果可能已经生成，请检查结果目录。")


if __name__ == "__main__":
    main()