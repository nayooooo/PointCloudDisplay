---
name: pointcloud-display
description: >
  PointCloudDisplay 是一个基于 Flask + Flask-SocketIO 的实时点云 Web 可视化库，
  专为 STM32MP157 等嵌入式 Linux 平台设计。
  当用户需要编写点云可视化代码、使用 PointCloudDisplay 库、或修改 index.html 前端时
  应加载此 Skill。
  触发词：点云、PointCloudDisplay、server.py、index.html、Flask点云、雷达可视化、
  实时点云、STM32MP157 点云。
agent_created: true
---

# PointCloudDisplay 实时点云 Web 可视化库

## 概述

PointCloudDisplay 将雷达/传感器点云数据通过 WebSocket 实时推送至浏览器，
利用 Three.js 在浏览器中渲染交互式 3D 点云场景。
专为嵌入式 Linux 平台设计，资源占用极小。

## 项目结构

```
PointCloudDisplay/
├── __init__.py        # 导出 Server 类
├── server.py          # Flask + SocketIO 后端（96 行）
├── templates/
│   └── index.html     # Three.js 3D 前端（约 720 行）
├── pyproject.toml     # 项目元数据，依赖 flask + flask-socketio
└── README.md
```

## 后端 API

### 创建服务器

```python
from PointCloudDisplay import Server

server = Server(
    coord_mode='spherical',   # 'spherical' 或 'cartesian'
    host='0.0.0.0',           # 绑定的 IP
    port=5000,                # 端口号
    angle_unit='deg',         # 角度单位: 'deg' 或 'rad'
    velocity_scale=2.0        # 速度箭头放大倍数
)
```

参数校验：coord_mode 只能是 `'spherical'` 或 `'cartesian'`，
angle_unit 只能是 `'deg'` 或 `'rad'`，传错会抛出 ValueError。

### 启动服务器

```python
server.start()
```

服务器在守护线程中运行，不阻塞主线程。
重复调用 start() 不会重复启动。

### 推送数据

```python
server.push(data)
```

data 必须是 dict，格式：
```python
{
    "Type": 0,
    "Flag": 0,
    "TotalLength": 0,
    "Point": [
        {
            "range_or_x": 5.0,       # 球坐标: 距离; 笛卡尔: X
            "azimath_or_y": 30.0,    # 球坐标: 方位角; 笛卡尔: Y
            "elevation_or_z": 5.0,   # 球坐标: 俯仰角; 笛卡尔: Z
            "velocity": 1.5,         # 速度(标量，可选)
            "velocity_x": 1.2,       # 速度分量(可选)
            "velocity_y": 0.3,
            "velocity_z": -0.5,
            "snr": 15                # 信噪比(可选)
        }
    ]
}
```

## 前端功能（index.html）

### 界面布局

- 左上角：控制面板（复选框、滑块、颜色选择器、按钮）
- 右上角：信息面板（状态、坐标模式、数据来源、点数、相机距离、相机坐标）
- 顶部居中：模式徽章（黄色=演示，绿色=实时）

### 相机控制

| 操作 | 鼠标 | 效果 |
|------|------|------|
| 旋转 | 左键拖拽 | 绕原点旋转，上下半球手感一致 |
| 平移 | 中键拖拽 | 移动注视点+相机 |
| 缩放 | 滚轮 | 拉近/拉远 |

磁吸系统：靠近 XY/XZ/YZ 三个主平面时柔和吸附。

### 演示模式

- 无服务器时自动启动，或手动点击"切换演示模式"按钮
- 生成约 72 个点模拟人体在 XZ 地面走 8 字
- 坐标系统：Y 轴朝上（高度），XZ 平面为地面

### 可配置项

- 速度箭头显示/隐藏
- SNR 颜色映射（蓝→青→绿→黄→红）
- 坐标轴标签显示/隐藏
- XY/YZ 垂直网格显示/隐藏（默认关闭）
- XZ/XY/YZ 网格间距（数字输入，最小 0.05m）
- 速度比例尺（滑块 0~10）
- 地面主色/辅色/底色（颜色选择器）

### 默认颜色

- 背景/雾：`#0a0f14`
- 地面主色：`#3a5060` RGB(58,80,96)
- 地面辅色：`#13293a` RGB(19,41,58)
- 地面底色：`#353940` RGB(53,57,64)
- 默认相机位置：(-2, 3, -7)

## 坐标系统

### Three.js 右手系

- X 轴：红色，向右
- Y 轴：绿色，向上（高度）
- Z 轴：蓝色，向前

### 球坐标转换

在演示模式生成和前端解析中统一使用：

```
azimuth = atan2(z, x)     # XZ 地面方位角
elevation = atan2(y, groundR)  # 仰角（从地面到点的角度）

笛卡尔 → 球坐标：r=√(x²+y²+z²), az=atan2(z,x), el=atan2(y,√(x²+z²))
球坐标 → 笛卡尔：x=r·cos(el)·cos(az), z=r·cos(el)·sin(az), y=r·sin(el)
```

## 前端修改注意事项

修改 index.html 时需注意以下几处映射关系：

1. **球坐标转换**——`pushSpherical`（生成端）和 `parsePoints`（接收端）的公式必须一致，
   否则 Y/Z 轴会互换导致坐标系错乱
2. **坐标轴方向**——Y 轴朝上，XZ 为地面平面，Three.js 的 GridHelper 默认铺在 XZ 平面
3. **相机翻转**——`setupOrbit` 中 theta 方向的 `flip` 变量控制上下半球手感统一，
   只对 theta 翻转，phi 不翻（否则 PI/2 处出现死墙）
4. **几何体复用**——`updateScene` 中点数不变时复用 BufferGeometry，
   只在点数变化时重建，确保 GPU 性能
5. **吸附系统**——`snapAngle` 使用平方曲线 `t²` 实现越近吸力越大的效果
6. **演示模式坐标**——演示人的位置和关节偏移需与 XZ 地面网格对齐，
   高度沿 Y 轴，`Math.max(0.01, y)` 防止点穿到地面以下

## 核心设计决策

- `async_mode='threading'`：兼容 STM32MP157 等不支持 eventlet/gevent 的嵌入式环境
- `daemon=True`：守护线程，主程序退出时自动关闭
- `use_reloader=False, log_output=False`：关闭开发功能，节省资源
- 前端零依赖后端：`file://` 协议下自动从 CDN 加载 Socket.IO，可直接离线使用
- 演示模式走相同渲染管线：保证演示效果与真实数据一致

## 典型用例

```python
# 完整示例：在 STM32MP157 上运行
from PointCloudDisplay import Server
import time

server = Server('spherical', '0.0.0.0', 5000)
server.start()

# 主循环：采集传感器数据并推送
while True:
    data = your_sensor.read_frame()  # 你的传感器驱动
    server.push(data)
    time.sleep(0.05)  # 20Hz
```
