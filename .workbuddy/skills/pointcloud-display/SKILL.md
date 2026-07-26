---
name: pointcloud-display
description: >
  PointCloudDisplay 是一个基于 Flask + Flask-SocketIO 的实时点云 Web 可视化库，
  专为 STM32MP157 等嵌入式 Linux 平台设计。
  当用户需要编写点云可视化代码、使用 PointCloudDisplay 库、或修改前端文件时
  应加载此 Skill。
  触发词：点云、PointCloudDisplay、server.py、index.html、app.js、style.css、Flask点云、
  雷达可视化、实时点云、STM32MP157 点云。
agent_created: true
---

# PointCloudDisplay 实时点云 Web 可视化库

## 概述

将雷达/传感器点云数据通过 WebSocket 实时推送至浏览器，Three.js 渲染交互式 3D 点云场景。
专为嵌入式 Linux 平台设计（STM32MP157），资源占用极小，支持 `file://` 直接离线打开。

## 项目结构

```
PointCloudDisplay/
├── __init__.py              # 导出 Server 类
├── server.py                # Flask + SocketIO 后端
├── static/
│   ├── style.css            # 全部 CSS 样式
│   └── app.js               # 全部 JavaScript 逻辑（约 980 行）
├── templates/
│   └── index.html           # HTML 结构（约 120 行）
├── pyproject.toml
└── README.md
```

前端拆分为 HTML/CSS/JS 三文件，通过 `location.protocol === 'file:'` 动态选择路径：
- `file://`：相对路径 `../static/style.css`、`../static/app.js`
- Flask：`/static/style.css`、`/static/app.js`

## 后端 API

### 创建与启动

```python
from PointCloudDisplay import Server

server = Server(
    coord_mode='spherical',     # 'spherical' 或 'cartesian'
    host='0.0.0.0', port=5000,
    angle_unit='deg',           # 'deg' 或 'rad'
    velocity_scale=2.0
)
server.start()                  # 守护线程中运行
server.push(data)               # 广播数据帧
```

### 数据格式

```python
{
    "Type": 0, "Flag": 0, "TotalLength": 0,
    "Point": [{
        "range_or_x": 5.0,         # 距离（球坐标）或 X（笛卡尔）
        "azimath_or_y": 30.0,      # 方位角 或 Y
        "elevation_or_z": 5.0,     # 俯仰角 或 Z
        "velocity": 1.5,           # 速度标量（可选）
        "velocity_x": 1.2,         # 速度分量（可选）
        "velocity_y": 0.3, "velocity_z": -0.5,
        "snr": 15                  # 信噪比（可选）
    }]
}
```

## 前端功能

### 界面布局

- **左上角**：控制面板（复选框、滑块、数字输入、颜色选择器、按钮）
- **右上角**：信息面板（状态、坐标模式、数据来源、点数、相机距离、视角坐标、中心坐标+归零按钮）
- **顶部居中**：模式徽章（黄色=演示，绿色=实时）

### 相机控制

| 操作 | 鼠标 | 效果 |
|------|------|------|
| 旋转 | 左键拖拽 | 绕注视点旋转，上下半球手感一致 |
| 平移 | 中键拖拽 | 移动注视点+相机 |
| 缩放 | 滚轮 | 拉近/拉远 |

磁吸系统：靠近 XY/XZ/YZ 三个主平面（phi=0/π/2, theta=0/π/2/π/3π/2）时平方曲线柔和吸附。
归零按钮：一键将注视点重置到 (0,0,0)。

### 演示模式

- 无服务器时自动启动，支持手动切换
- 可配置人数（1-10，滑块），第一人在原点走 8 字，其余人随机位置出现（距原点 2-8m）并持续走动
- 每人体模型约 72 点（躯干/头部/四肢/噪声），位置跨帧保留
- 减少人数时随机移除附加人，永不删除第一人
- 坐标系统：Y 轴朝上（高度），XZ 平面为地面

### SNR 颜色配置弹窗

- 按钮打开弹窗，支持自定义分段数（5-20）
- 每段独立设置 **SNR 阈值** + **颜色**
- 分段数变化时自动生成彩虹渐变（纯蓝→青→绿→黄→纯红）
- 可设置最大 SNR 值，手动输入的 SNR 不超过上限
- "等间距"按钮：自动按 0 到 max 均匀分配
- 导出/导入 JSON 配置文件（兼容新旧格式，含 maxSnr）

### DBSCAN 点云聚类

- 控制面板底部聚类区域（分隔线）
- 邻域半径 ε 滑块（默认 0.5，范围 0.1-5.0）
- 最少点数滑块（默认 5，范围 3-30）
- 启用后自动 DBSCAN 聚类，噪点过滤，每个聚类渲染彩色包围盒轮廓

### 完整可配置项列表

| 类别 | 项目 |
|------|------|
| 显示开关 | 速度箭头、SNR颜色、坐标轴标签、XY网格、YZ网格、点云聚类 |
| 演示 | 人数（1-10）、速度比例尺（0-10） |
| 网格 | XZ/XY/YZ 间距（数字输入，min 0.05m） |
| 颜色 | 地面主色、辅色、底色（color picker） |
| 聚类 | ε 邻域半径（0.1-5.0）、最少点数（3-30） |
| SNR | 分段数（5-20）、每段SNR阈值+颜色、最大SNR、等间距、导出/导入 |

### 默认值速查

| 项目 | 默认值 |
|------|--------|
| 背景/雾 | `#0a0f14` |
| 地面主色 | `#3a5060` RGB(58,80,96) |
| 地面辅色 | `#13293a` RGB(19,41,58) |
| 地面底色 | `#353940` RGB(53,57,64) |
| 相机位置 | (-2, 3, -7) |
| 聚类 ε | 0.5 |
| 聚类 minPts | 5 |
| SNR 默认分段 | 5段：0→蓝, 10→青, 20→绿, 30→黄, 40→红 |
| SNR max | 40 |

## 坐标系统

Three.js 右手系：X 红→右，Y 绿→上（高度），Z 蓝→前。

球坐标转换（演示数据生成和前端解析一致）：
```
azimuth = atan2(z, x)              # XZ 地面方位角
elevation = atan2(y, sqrt(x²+z²)) # 仰角

笛卡尔 → 球坐标：r=√(x²+y²+z²), az=atan2(z,x), el=atan2(y,√(x²+z²))
球坐标 → 笛卡尔：x=r·cos(el)·cos(az), z=r·cos(el)·sin(az), y=r·sin(el)
```

## 修改注意事项

1. **球坐标一致性**：`pushSpherical` 和 `parsePoints` 公式必须匹配，否则 Y/Z 互换
2. **Y 轴朝上**：GridHelper 默认铺在 XZ 平面，人体高度沿 Y
3. **相机翻转仅 theta**：`flip` 只对 theta 翻转，phi 保持 `-= dy * 0.008`（PI/2 处不翻）
4. **几何体复用**：点数不变时复用 BufferGeometry，只 `needsUpdate=true`
5. **snapAngle 平方曲线**：`t²` 实现越近吸力越强
6. **防穿地**：`Math.max(0.01, y)` 在 `addCluster` 中
7. **DBSCAN 噪点过滤**：开启聚类后非聚类点不显示，用 `clusterGroup` 存放包围盒
8. **演示人数持久化**：`demoBases` 全局数组跨帧保留位置，增减人时保留索引 0

## 核心设计决策

- `async_mode='threading'`：兼容 STM32MP157 等无 eventlet/gevent 的嵌入式环境
- `daemon=True`：守护线程，主程序退出自动关闭
- `use_reloader=False, log_output=False`：关闭开发功能，节省资源
- 前端三文件拆分 + 协议自适应路径：`file://` 和 Flask 双环境无缝
- 演示模式走相同渲染管线：演示效果与真实数据一致
- DBSCAN 按空间距离（欧氏距离 < ε）聚类，噪点自动过滤

## 典型用例

```python
from PointCloudDisplay import Server
import time

server = Server('spherical', '0.0.0.0', 5000)
server.start()

while True:
    data = your_sensor.read_frame()
    server.push(data)
    time.sleep(0.05)  # 20Hz
```
