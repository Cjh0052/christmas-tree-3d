# -*- coding: utf-8 -*-
"""
花里胡哨 3D 圣诞树  (Python + Plotly)
功能：分层针叶树冠 / 螺旋彩灯 / 彩球挂件 / 树顶金星 / 环绕雪花 / 礼物盒 / 旋转动画
运行：py -3.12 christmas_tree_3d.py
输出：christmas_tree_3d.html（浏览器打开，可拖拽旋转、缩放、播放动画）
"""

import numpy as np
import plotly.graph_objects as go

# ----------------------------------------------------------------------
# 配色方案（华丽高饱和）
# ----------------------------------------------------------------------
GREENS = ["#0b6e2d", "#118a3a", "#16a34a", "#1db954", "#22c55e"]
ORNAMENT_COLORS = ["#ff2d55", "#ffd60a", "#ff9500", "#5ac8fa", "#af52de",
                   "#ff375f", "#ffe066", "#34c759", "#ffffff", "#ff6b9d"]
LIGHT_COLORS = ["#ffe66d", "#ff5e78", "#7df9ff", "#b388ff", "#ffd166", "#06d6a0"]

rng = np.random.default_rng(20261219)

fig = go.Figure()

# ----------------------------------------------------------------------
# 1. 分层树冠（五层圆锥叠成一棵饱满的树）
# ----------------------------------------------------------------------
LAYERS = [
    # 底部半径, 高度范围 z0 -> z1
    (1.90, 0.30, 1.70),
    (1.62, 1.25, 2.65),
    (1.34, 2.20, 3.55),
    (1.06, 3.10, 4.35),
    (0.78, 3.95, 5.10),
]

def cone_surface(radius, z0, z1, color, n_theta=48, n_z=14):
    theta = np.linspace(0, 2 * np.pi, n_theta)
    z = np.linspace(z0, z1, n_z)
    TH, Z = np.meshgrid(theta, z)
    R = radius * (1 - (Z - z0) / (z1 - z0))
    X = R * np.cos(TH)
    Y = R * np.sin(TH)
    return go.Surface(
        x=X, y=Y, z=Z,
        colorscale=[[0, color], [1, color]],
        showscale=False, opacity=0.96,
        lighting=dict(ambient=0.55, diffuse=0.9, specular=0.4, roughness=0.55),
        hoverinfo="skip",
    )

for i, (r, z0, z1) in enumerate(LAYERS):
    fig.add_trace(cone_surface(r, z0, z1, GREENS[i % len(GREENS)]))

# ----------------------------------------------------------------------
# 2. 树干
# ----------------------------------------------------------------------
def cylinder(radius, z0, z1, color, n_theta=24):
    theta = np.linspace(0, 2 * np.pi, n_theta)
    z = np.linspace(z0, z1, 12)
    TH, Z = np.meshgrid(theta, z)
    X = radius * np.cos(TH)
    Y = radius * np.sin(TH)
    return go.Surface(
        x=X, y=Y, z=Z, colorscale=[[0, color], [1, color]],
        showscale=False, opacity=1.0, hoverinfo="skip",
    )

fig.add_trace(cylinder(0.28, 0.0, 0.55, "#7a4a21"))

# ----------------------------------------------------------------------
# 3. 螺旋彩灯（沿每层外缘绕螺旋上升）
# ----------------------------------------------------------------------
for li, (radius, z0, z1) in enumerate(LAYERS):
    turns = 2.2
    t = np.linspace(0, 1, 120)
    theta = 2 * np.pi * turns * t + li * 0.6
    rr = radius * 0.96
    x = rr * np.cos(theta)
    y = rr * np.sin(theta)
    z = z0 + (z1 - z0) * t
    fig.add_trace(go.Scatter3d(
        x=x, y=y, z=z, mode="lines",
        line=dict(color="#2d1b00", width=3), opacity=0.55, hoverinfo="skip",
    ))
    # 彩灯灯泡（沿螺旋点缀）
    bulb_idx = np.linspace(0, len(t) - 1, 26).astype(int)
    fig.add_trace(go.Scatter3d(
        x=x[bulb_idx], y=y[bulb_idx], z=z[bulb_idx],
        mode="markers",
        marker=dict(
            size=7,
            color=[LIGHT_COLORS[k % len(LIGHT_COLORS)] for k in bulb_idx],
            symbol="circle",
            line=dict(width=1, color="white"),
        ),
        hoverinfo="skip",
    ))

# ----------------------------------------------------------------------
# 4. 彩球挂件（随机贴在树冠表面）
# ----------------------------------------------------------------------
ball_x, ball_y, ball_z, ball_c = [], [], [], []
for radius, z0, z1 in LAYERS:
    n_balls = 26
    theta = rng.uniform(0, 2 * np.pi, n_balls)
    frac = rng.uniform(0.15, 0.92, n_balls)
    rr = radius * (1 - frac) * 0.97
    ball_x.extend(rr * np.cos(theta))
    ball_y.extend(rr * np.sin(theta))
    ball_z.extend(z0 + (z1 - z0) * frac)
    ball_c.extend([ORNAMENT_COLORS[k % len(ORNAMENT_COLORS)] for k in range(n_balls)])

fig.add_trace(go.Scatter3d(
    x=ball_x, y=ball_y, z=ball_z, mode="markers",
    marker=dict(size=10, color=ball_c, symbol="circle",
                line=dict(width=1.5, color="rgba(255,255,255,0.85)"),
                opacity=0.98),
    hoverinfo="skip",
))

# ----------------------------------------------------------------------
# 5. 树顶金星（八芒星 + 光晕）
# ----------------------------------------------------------------------
def star_points(zc, r_outer=0.32, r_inner=0.13, n=8):
    theta = np.linspace(0, 2 * np.pi, n * 2, endpoint=False)
    r = np.where(np.arange(n * 2) % 2 == 0, r_outer, r_inner)
    return r * np.cos(theta), r * np.sin(theta), np.full_like(theta, zc)

sx, sy, sz = star_points(5.28)
fig.add_trace(go.Mesh3d(
    x=sx, y=sy, z=sz, i=list(range(1, 2 * 8)), j=[0] * (2 * 8 - 1),
    k=list(range(2, 2 * 8 + 1)) + [1],
    color="#ffd60a", opacity=1.0, hoverinfo="skip",
))
# 光晕
fig.add_trace(go.Scatter3d(
    x=[0], y=[0], z=[5.28], mode="markers",
    marker=dict(size=26, color="#ffe66d", opacity=0.35,
                line=dict(width=0)), hoverinfo="skip",
))

# ----------------------------------------------------------------------
# 6. 树下礼物盒（彩色方块 + 丝带）
# ----------------------------------------------------------------------
gifts = [
    (-1.35, -0.45, 0.34, "#ff2d55"),
    (1.25, -0.55, 0.30, "#5ac8fa"),
    (-0.55, 1.25, 0.28, "#ffd60a"),
    (0.95, 1.05, 0.24, "#af52de"),
]
for gx, gy, gs, gc in gifts:
    # 盒体
    fig.add_trace(go.Mesh3d(
        x=[gx-gs, gx+gs, gx+gs, gx-gs, gx-gs, gx+gs, gx+gs, gx-gs],
        y=[gy-gs, gy-gs, gy+gs, gy+gs, gy-gs, gy-gs, gy+gs, gy+gs],
        z=[0.0, 0.0, 0.0, 0.0, gs*1.6, gs*1.6, gs*1.6, gs*1.6],
        i=[0, 0, 0, 1, 1, 2, 3, 4, 4, 5, 6, 7],
        j=[1, 3, 4, 2, 5, 3, 2, 5, 7, 6, 6, 7],
        k=[2, 7, 5, 6, 6, 1, 6, 1, 6, 2, 3, 3],
        color=gc, opacity=0.95, hoverinfo="skip",
    ))
    # 丝带（白色十字）
    fig.add_trace(go.Scatter3d(
        x=[gx-gs, gx+gs], y=[gy, gy], z=[gs*1.62, gs*1.62],
        mode="lines", line=dict(color="white", width=4), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter3d(
        x=[gx, gx], y=[gy-gs, gy+gs], z=[gs*1.62, gs*1.62],
        mode="lines", line=dict(color="white", width=4), hoverinfo="skip",
    ))

# ----------------------------------------------------------------------
# 7. 环绕飘落雪花（两层环形 + 随机散布）
# ----------------------------------------------------------------------
snow_n = 220
snow_theta = rng.uniform(0, 2 * np.pi, snow_n)
snow_r = rng.uniform(2.4, 4.6, snow_n)
snow_x = snow_r * np.cos(snow_theta)
snow_y = snow_r * np.sin(snow_theta)
snow_z = rng.uniform(0.2, 6.2, snow_n)

fig.add_trace(go.Scatter3d(
    x=snow_x, y=snow_y, z=snow_z, mode="markers",
    marker=dict(size=4, color="white", opacity=0.85, symbol="circle"),
    name="雪花", hoverinfo="skip",
))

# 地面雪圈
ground_theta = np.linspace(0, 2 * np.pi, 80)
fig.add_trace(go.Scatter3d(
    x=3.2 * np.cos(ground_theta), y=3.2 * np.sin(ground_theta),
    z=np.zeros_like(ground_theta),
    mode="lines", line=dict(color="rgba(255,255,255,0.5)", width=2),
    hoverinfo="skip",
))

# ----------------------------------------------------------------------
# 8. 动画：绕树旋转 24 帧
# ----------------------------------------------------------------------
frames = []
N_FRAME = 24
for f in range(N_FRAME):
    angle = f * 360 / N_FRAME
    frames.append(go.Frame(
        layout=go.Layout(
            scene_camera=dict(
                eye=dict(
                    x=3.6 * np.cos(np.radians(angle)),
                    y=3.6 * np.sin(np.radians(angle)),
                    z=2.4,
                ),
                center=dict(x=0, y=0, z=2.4),
                up=dict(x=0, y=0, z=1),
            )
        )
    ))

fig.frames = frames

# ----------------------------------------------------------------------
# 9. 场景与样式
# ----------------------------------------------------------------------
fig.update_layout(
    title=dict(
        text="🎄  花里胡哨 3D 圣诞树  ·  Merry Christmas 2026  ✨",
        font=dict(size=22, color="#ffd60a", family="Arial Black"),
        x=0.5,
    ),
    scene=dict(
        xaxis=dict(visible=False, range=[-4.8, 4.8]),
        yaxis=dict(visible=False, range=[-4.8, 4.8]),
        zaxis=dict(visible=False, range=[0, 6.4]),
        aspectmode="cube",
        bgcolor="#050714",
        camera=dict(eye=dict(x=3.6, y=3.6, z=2.4)),
    ),
    paper_bgcolor="#050714",
    showlegend=False,
    margin=dict(l=0, r=0, t=60, b=0),
    updatemenus=[dict(
        type="buttons", showactive=False,
        buttons=[
            dict(label="▶ 播放旋转", method="animate",
                 args=[None, dict(frame=dict(duration=80, redraw=True),
                                  fromcurrent=True, mode="immediate")]),
            dict(label="⏸ 暂停", method="animate",
                 args=[[None], dict(frame=dict(duration=0), mode="immediate")]),
        ],
        x=0.02, y=0.05,
    )],
)

OUT = "christmas_tree_3d.html"
fig.write_html(OUT, auto_play=True)
print(f"✅ 已生成: {OUT}")
print("用浏览器打开该文件即可拖拽旋转、缩放、播放动画。")
