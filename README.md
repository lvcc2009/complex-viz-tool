# complex-viz-tool
通过颜色域映射法、三维曲面法和双曲面拆分法等绘制复变函数。Plot complex functions using methods such as color domain mapping, three-dimensional surface rendering, and real/imaginary surface decomposition.
复变函数可视化工具

📖 项目简介
一个用于探索复变函数几何与结构的交互式桌面应用。
面向数学学习者、教育者以及对复分析感兴趣的朋友——无需高深的编程知识，开箱即用。

✨ 核心功能
模式	描述
颜色域映射法	在复平面上绘制颜色编码图，色相表示幅角，亮度表示模长。支持等值线与网格叠加。
三维曲面法	沿用户指定的参数路径（直线、圆等），绘制函数值在三维空间中的轨迹。
双曲面拆分法	分别绘制实部与虚部的三维曲面，便于观察柯西-黎曼方程与奇点分布。
截面动画模式	对含参函数（如 
f
(
z
)
=
z
c
f(z)=z 
c
 ），通过滑块调节参数，实时观察分支切割的动态变化。
🛠 技术栈
前端框架：PyQt5

计算引擎：NumPy

绘图引擎：Matplotlib

交互支持：拖拽旋转、滚轮缩放、悬停坐标显示

🚀 快速开始
环境要求
Python 3.8+

pip（Python包管理器）

安装与运行
bash
# 克隆仓库
git clone https://github.com/yourname/complex-viz-tool.git
cd complex-viz-tool

# 安装依赖
pip install -r requirements.txt

# 启动应用
python main.py
基本操作
在输入框中键入函数表达式（例如 z**2 + 1）

选择可视化模式

点击“生成”按钮

使用鼠标拖拽或滚轮调整视图

📂 目录结构
text
complex-viz-tool/
├── main.py                # 入口文件
├── ui/                    # PyQt5 界面组件
├── core/                  # 计算与绘图逻辑
├── resources/             # 预设示例与配置
├── requirements.txt       # 依赖列表
└── README.md              # 项目说明
🧪 预设示例
z**2 —— 经典的平方映射

exp(z) —— 指数函数

1/z —— 极点与奇点观察

z**c —— 含参函数（配合动画模式使用）

📌 设计目标
低门槛：无需编程基础，打开即用

高可玩性：多模式切换与实时参数调整，鼓励探索式学习

视觉简洁：冷色调配色，突出数学本身的秩序感

🤝 贡献指南
欢迎提交 Issue 或 Pull Request。
在提交代码前，请确保代码风格与现有逻辑一致，并附带简要的功能说明。
