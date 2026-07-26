# PointCloudDisplay

用于 STM32MP157 等 Linux 平台的实时点云 Web 显示库。基于 Flask + Flask-SocketIO，浏览器通过 WebSocket 接收数据并实时渲染 3D 点云。

## 安装

```bash
pip install .
```

## 使用

```python
from PointCloudDisplay import Server

server = Server(
    coord_mode='spherical',   # 'spherical' 或 'cartesian'
    host='0.0.0.0',
    port=5000,
)
server.start()

# 推送一帧数据，所有已连接的浏览器客户端会立即刷新
server.push({
    "Type": 0,
    "Flag": 0,
    "TotalLength": 0,
    "Point": [
        {
            "range_or_x": 5.0,
            "azimath_or_y": 30.0,
            "elevation_or_z": 5.0,
            "velocity": 1.2,
            "snr": 15,
        },
    ],
})
```

## 浏览器界面

- 左键拖动旋转，滚轮缩放。
- 勾选“显示速度箭头”可查看每个点的速度方向；速度为 0 时不绘制箭头。
- 勾选“显示 SNR 颜色”会按 SNR 值对点着色；默认关闭，所有点为固定蓝色。
- 同一个 `index.html` 既由 Flask 服务端提供，也可以直接用浏览器打开（`file://` 或本地静态服务器）。未连接到 Server 时会自动进入演示模式，生成随机点云以便查看效果。

## 坐标说明

- `spherical`：输入字段按 `(range, azimuth, elevation)` 解析，其中角度单位为度数，可在构造时通过 `angle_unit='rad'` 改为弧度。
- `cartesian`：输入字段按 `(x, y, z)` 直接显示。
- 速度支持三种形式：
  - 标量 `velocity`：箭头方向按该点相对原点的径向方向绘制。
  - 数组 `velocity: [vx, vy, vz]`：按给定矢量绘制箭头。
  - 分量 `velocity_x`、`velocity_y`、`velocity_z`：按给定分量绘制箭头。
- 矢量速度模长为 0 时不绘制箭头。
