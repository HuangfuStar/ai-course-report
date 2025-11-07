# 路径规划算法对比研究：A* 与 Jump Point Search

## 项目描述
本项目为人工智能课程论文《超越A*——优化大型地图上的路径规划》的代码实现部分，旨在复现基础A*算法，实现Jump Point Search算法，并通过系统的实验对比两者在不同类型和尺寸的地图上的性能表现。

## 项目目标
- **复现A***：实现一个标准的A*算法作为性能基线
- **实现JPS**：实现Jump Point Search算法，深入理解其"跳跃"与"强制邻居"核心思想  
- **性能对比**：在多种地图类型上量化对比两种算法的节点扩展数、运行时间与路径长度
- **数据可视化**：生成可直接用于课程论文的图表、数据和可视化结果

## 技术特点
- 模块化设计，便于扩展和维护
- 完整的性能测试框架
- 丰富的可视化工具
- 详细的实验数据记录

## 项目文件树
```
pathfinding-benchmark/
│
├── README.md                          # 项目说明文档
├── requirements.txt                   # Python依赖包列表
├── main.py                           # 主程序入口
├── run_experiments.py                # 一键运行所有实验
│
├── algorithms/                       # 路径规划算法实现
│   ├── __init__.py
│   ├── a_star.py                    # A*算法实现
│   └── jps.py                       # JPS算法实现
│
├── utils/                           # 工具函数
│   ├── __init__.py
│   ├── map_generator.py             # 地图生成器
│   └── visualizer.py                # 结果可视化工具
│
├── experiments/                     # 实验相关代码
│   ├── __init__.py
│   └── benchmark.py                 # 性能对比实验
│
├── maps/                           # 地图数据
│   ├── random/                     # 随机生成的地图
│   └── scenarios/                  # 预设场景地图
│
├── results/                        # 实验结果
│   ├── data/                       # 原始数据(JSON/CSV格式)
│   └── figures/                    # 生成的图表
│
└── tests/                         # 单元测试
    ├── test_a_star.py
    └── test_jps.py
```

## 环境依赖

### Python版本
- Python 3.8或更高版本

### 依赖包
创建虚拟环境并安装依赖：
```bash
conda create -n pathfinding python=3.8
conda activate pathfinding
pip install -r requirements.txt
```

`requirements.txt` 内容：
```
numpy==1.21.5
matplotlib==3.5.1
scipy==1.7.3
tqdm==4.64.0
pillow==9.0.1
```

## 快速开始

### 单次算法演示
```bash
# 在随机地图上对比两种算法
python main.py --map random --size 50 50 --start 5 5 --goal 45 45 --algorithm both

# 仅运行A*算法
python main.py --map random --size 50 50 --start 5 5 --goal 45 45 --algorithm astar

# 仅运行JPS算法  
python main.py --map random --size 50 50 --start 5 5 --goal 45 45 --algorithm jps
```

### 运行完整性能测试
```bash
# 运行完整的性能对比实验（生成所有图表和数据）
python run_experiments.py
```

或
```bash
python -m experiments.benchmark
```

## 实验设计

### 地图类型
1. **空旷地图 (Open Map)**
   - 障碍物比例：20%
   - 用途：测试算法在开阔环境的最佳情况性能

2. **迷宫地图 (Maze Map)** 
   - 使用深度优先搜索算法生成
   - 用途：测试算法在复杂环境的最坏情况性能

3. **房间地图 (Room Map)**
   - 模拟室内环境，包含房间和走廊
   - 用途：测试算法在结构化环境的表现

### 评估指标
- **成功率**：在限定时间内找到路径的比例
- **运行时间**：从调用算法到返回路径的CPU时间（毫秒）
- **节点扩展数**：算法运行时加入open_list的节点总数
- **路径长度**：最终路径的实际长度（考虑对角线移动）
- **内存使用**：算法运行过程中的峰值内存占用

### 实验规模
- **地图尺寸**：`[50×50, 100×100, 200×200]`
- **地图类型**：3种（空旷、迷宫、房间）
- **重复次数**：每种配置运行20次实验
- **起点终点**：每次实验随机选择可通过的起点和终点
- **总计实验**：3尺寸 × 3类型 × 20重复 = 180次实验/算法

## 算法实现细节

### A*算法特性
- 支持8方向移动（包含对角线）
- 三种启发函数可选：曼哈顿距离、欧几里得距离、切比雪夫距离
- 完整的路径重构和统计信息收集

### JPS算法特性
- 实现标准的Jump Point Search算法
- 支持直线和对角线跳跃
- 强制邻居检测和对称性剪枝
- 优化的递归跳跃实现

## 输出结果

### 数据文件
实验完成后，在 `results/data/` 目录下生成：
- `benchmark_results.json`：完整的实验原始数据
- `performance_summary.csv`：性能指标汇总表
- `algorithm_comparison.csv`：算法对比数据

### 可视化图表
在 `results/figures/` 目录下生成可直接用于论文的图表：
- `nodes_expanded_comparison.png`：节点扩展数对比图
- `execution_time_comparison.png`：运行时间对比图  
- `success_rate_comparison.png`：成功率对比图
- `path_quality_comparison.png`：路径质量对比图
- `performance_trend.png`：性能随地图尺寸变化趋势图
- `algorithm_visualization.png`：算法搜索过程可视化

### 论文数据表
自动生成LaTeX格式的数据表格：
- `performance_table.tex`：主要性能指标表格
- `statistical_test.tex`：统计显著性检验结果

## 预期实验结果

基于理论分析，我们预期：
1. **节点扩展数**：JPS相比A*减少60-90%
2. **运行时间**：JPS在开阔地图上比A*快3-10倍
3. **路径质量**：两种算法均能找到最优路径
4. **可扩展性**：地图尺寸越大，JPS优势越明显

## 扩展功能

### 添加新算法
在 `algorithms/` 目录下创建新的算法类，实现 `find_path` 接口即可集成到测试框架中。

### 自定义实验
修改 `experiments/benchmark.py` 中的实验参数：
- 地图尺寸范围
- 障碍物密度
- 评估指标权重
- 输出格式设置

## 故障排除

### 常见问题
1. **内存不足**：减少地图尺寸或实验重复次数
2. **运行时间过长**：调整实验规模或使用更小的地图
3. **可视化错误**：检查matplotlib后端设置

### 获取帮助
如遇到问题，请检查：
- 所有依赖包是否正确安装
- 地图文件是否存在于正确路径
- 输出目录是否具有写权限

## 论文整合指南

### 直接可用的内容
1. **性能对比图表**：直接插入论文的结果分析部分
2. **数据表格**：用于支撑论点的主要数据
3. **算法可视化**：展示算法工作原理的示意图

### 建议的论文结构
1. 引言：路径规划的重要性和A*算法的局限性
2. 相关工作：JPS算法的理论基础
3. 方法：算法实现细节和实验设计
4. 实验结果：使用本项目生成的图表和数据
5. 分析讨论：解释性能差异的原因
6. 结论：总结JPS的优势和适用场景

## 许可证
本项目仅供学术研究使用。
