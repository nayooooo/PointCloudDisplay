---
name: pointcloud-display
description: >
  PointCloudDisplay 是一个基于 Flask + Flask-SocketIO 的实时点云 Web 可视化库，
  专为 STM32MP157 等嵌入式 Linux 平台设计。
  当用户需要编写点云可视化代码、使用 PointCloudDisplay 库、或修改前端文件时应加载此 Skill。
  触发词：点云、PointCloudDisplay、server.py、index.html、app.js、style.css、
  Flask点云、雷达可视化、实时点云、STM32MP157 点云。
agent_created: true
---

# PointCloudDisplay 实时点云 Web 可视化库

## 概述

将雷达/传感器点云数据通过 WebSocket 实时推送至浏览器，Three.js 渲染交互式 3D 点云场景。
专为嵌入式 Linux 平台（STM32MP157）设计，零内存泄漏保障。

## 项目结构

```
PointCloudDisplay/
├── setup.py                  # pip install 入口
├── pyproject.toml            # 现代构建配置 + 静态文件打包
├── MANIFEST.in               # 打包清单（确保CSS/JS/HTML随包分发）
├── server.py                 # Flask + SocketIO 后端（96 行）
├── __init__.py               # 导出 Server 类
├── static/
│   ├── style.css             # CSS 样式（152 行）
│   └── app.js                # JavaScript 逻辑（~1000 行）
├── templates/
│   └── index.html            # HTML 结构（123 行）
├── docs/analysis/            # 分析报告
└── README.md
```

前端拆分为 HTML/CSS/JS 三文件，`location.protocol === 'file:'` 动态选择路径，
`file://` 双击和 Flask 服务均可用。

## 安装

```bash
pip install .        # 常规
pip install -e .     # 开发模式（改代码即生效）
```

## 后端 API

```python
from PointCloudDisplay import Server

server = Server(
    coord_mode='spherical',     # 'spherical' 或 'cartesian'
    host='0.0.0.0', port=5000,
    angle_unit='deg',           # 'deg' 或 'rad'
    velocity_scale=2.0
)
server.start()                  # 守护线程运行，不阻塞主线程
server.push(data)               # 广播数据帧
```

### 数据格式

```python
{
    "Type": 0, "Flag": 0, "TotalLength": 0,
    "Point": [{
        "range_or_x": 5.0, "azimath_or_y": 30.0, "elevation_or_z": 5.0,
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
| 旋转 | 左键拖拽 | 绕注视点旋转，theta 半球自动翻转 |
| 平移 | 中键拖拽 | 移动注视点+相机 |
| 缩放 | 滚轮 | radius ×1.08 / ×0.92 |
| 归零 | 右上按钮 | 注视点 → (0,0,0) |

磁吸系统：`snapAngle` 平方曲线，靠近关键面（phi=0/π/2/π，theta=0/π/2/π/3π/2）柔和吸附。

### 演示模式

- 无服务器时自动启动，支持手动切换
- 人数可配置 1-10（滑块），第一人在原点走 8 字，其余人随机位置出现（距原点 2-8m）
- 每人 72 个点（躯干 18 + 头 10 + 双臂 2×8 + 双腿 2×8 + 噪声 12）
- 增减人时保留索引 0，跨帧位置持久化

### SNR 颜色配置弹窗

- 分段数 5-20
- 每段独立 SNR 阈值 + 颜色，彩虹自动渐变（`rainbowRGB`）
- 最大 SNR 可设，手动输入不超过上限
- 等间距按钮自动均匀分配
- 导出/导入 JSON（含 `maxSnr`，兼容新旧格式）

### DBSCAN 点云聚类

- 控制面板底部聚类区（分隔线）
- ε 邻域半径（0.1-5.0，默认 0.5）
- 最少点数（3-30，默认 5）
- 聚类框颜色选择器（默认 `#0cac51` RGB(12,172,81)）
- 启用后自动 DBSCAN 聚类 + 噪点过滤 + 包围盒渲染

### 完整可配置项

| 类别 | 项目 | 默认值 |
|------|------|--------|
| 显示开关 | 箭头/SNR颜色/轴标签/XY网格/YZ网格/聚类 | 全关 |
| 演示 | 人数（1-10）、速度比例尺（0-10） | 1 / 2.0 |
| 网格 | XZ/XY/YZ 间距（min 0.05m） | 1.0 |
| 颜色 | 主色/辅色/底色 | `#3a5060`/`#13293a`/`#353940` |
| 聚类 | ε/mPts/框颜色 | 0.5 / 5 / `#0cac51` |
| SNR | 分段数/阈值/颜色/max | 5段 0→蓝 10→青 20→绿 30→黄 40→红 / max=40 |

### 其他默认值

| 项目 | 默认值 |
|------|--------|
| 背景/雾 | `#0a0f14`，雾距 20-200 |
| 相机位置 | (-2, 3, -7) |
| 帧率 | 20Hz (50ms) |

## 坐标系统

Three.js 右手系：X 红→右，Y 绿→上，Z 蓝→前。

球坐标转换（演示生成和前端解析一致）：
```
azimuth = atan2(z, x)              # XZ 地面方位角
elevation = atan2(y, sqrt(x²+z²)) # 仰角
```

## 修改注意事项

1. **球坐标一致性**：`pushSpherical` 和 `parsePoints` 公式必须匹配
2. **Y 轴朝上**：GridHelper 默认铺在 XZ 平面
3. **相机翻转仅 theta**：`flip` 只对 theta，phi 不翻（PI/2 处不翻）
4. **几何体复用**：点数不变时复用 BufferGeometry，只 `needsUpdate=true`
5. **snapAngle 平方曲线**：`t²` 实现越近吸力越强
6. **防穿地**：`Math.max(0.01, y)`
7. **disposeObject 递归**：移除 Three.js 对象前必须 `traverse` 逐个 dispose geometry/material
8. **cleanup on unload**：页面卸载时 `forceContextLoss` + `dispose` + 移除 canvas DOM 节点
9. **addCluster 必须在 for 循环外**：否则每帧每人创建新闭包导致内存泄漏

## 核心设计决策

- `async_mode='threading'`：兼容 STM32MP157 等无 eventlet/gevent 环境
- `daemon=True`：守护线程
- `use_reloader=False, log_output=False`：关闭开发功能
- 三文件拆分 + 协议自适应路径：`file://` 和 Flask 双环境
- 演示模式走相同渲染管线
- 零内存泄漏：`disposeObject` 递归释放 + `cleanup` 卸载清理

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
