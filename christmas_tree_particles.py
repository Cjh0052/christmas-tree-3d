# -*- coding: utf-8 -*-
"""
3D 粒子动态圣诞树  (Python + Plotly)
纯粒子构成：多层粒子树冠 / 螺旋流光粒子串 / 彩色挂饰粒子 / 顶部星芒 /
环绕星尘 / 飘落雪花 / 发光脉冲，24 帧环绕旋转 + 彩灯明暗呼吸。
运行：py -3.12 christmas_tree_particles.py
输出：christmas_tree_particles.html
"""

import numpy as np
import plotly.graph_objects as go

rng = np.random.default_rng(20261219)

# ----------------------------------------------------------------------
# 树冠参数：半径 / 高度区间
# ----------------------------------------------------------------------
LAYERS = [
    (1.95, 0.35, 1.75),
    (1.65, 1.30, 2.70),
    (1.36, 2.25, 3.60),
    (1.08, 3.15, 4.40),
    (0.80, 4.00, 5.15),
]

# 树冠绿色粒子（由深到浅）
GREEN_PALETTE = ["#065f26", "#0b7a30", "#12933c", "#1bb54f", "#2ed573"]
ORNAMENT = ["#ff2d55", "#ffd60a", "#ff9500", "#5ac8fa", "#af52de",
            "#ff375f", "#ffe066", "#34c759", "#ffffff", "#ff6b9d"]
LIGHT = ["#ffe66d", "#ff5e78", "#7df9ff", "#b388ff", "#ffd166", "#06d6a0"]

fig = go.Figure()

# ----------------------------------------------------------------------
# 1. 树冠粒子云：每一层在锥体内撒随机粒子，半径越往上越小
# ----------------------------------------------------------------------
tree_x, tree_y, tree_z, tree_c, tree_s = [], [], [], [], []
for li, (radius, z0, z1) in enumerate(LAYERS):
    n = 900
    frac = rng.uniform(0, 1, n)                       # 纵向位置
    theta = rng.uniform(0, 2 * np.pi, n)
    # 外缘留一层“壳”，内部密度稍低，形成蓬松感
    shell = rng.uniform(0.55, 1.0, n)
    rr = radius * (1 - frac) * shell
    x = rr * np.cos(theta)
    y = rr * np.sin(theta)
    z = z0 + (z1 - z0) * frac
    tree_x.extend(x)
    tree_y.extend(y)
    tree_z.extend(z)
    color = GREEN_PALETTE[li]
    tree_c.extend([color] * n)
    tree_s.extend(rng.uniform(3, 7, n))

fig.add_trace(go.Scatter3d(
    x=tree_x, y=tree_y, z=tree_z, mode="markers",
    marker=dict(size=tree_s, color=tree_c, opacity=0.85,
                line=dict(width=0), symbol="circle"),
    hoverinfo="skip", name="树冠粒子",
))

# ----------------------------------------------------------------------
# 2. 螺旋流光粒子串：沿每层外缘盘旋，粒子更亮更大
# ----------------------------------------------------------------------
for li, (radius, z0, z1) in enumerate(LAYERS):
    turns = 2.4
    t = np.linspace(0, 1, 150)
    theta = 2 * np.pi * turns * t + li * 0.7
    rr = radius * 0.98
    x = rr * np.cos(theta)
    y = rr * np.sin(theta)
    z = z0 + (z1 - z0) * t
    # 灯串主线
    fig.add_trace(go.Scatter3d(
        x=x, y=y, z=z, mode="lines",
        line=dict(color="#1a1000", width=2), opacity=0.4, hoverinfo="skip",
    ))
    idx = np.linspace(0, len(t) - 1, 30).astype(int)
    fig.add_trace(go.Scatter3d(
        x=x[idx], y=y[idx], z=z[idx], mode="markers",
        marker=dict(size=9, color=[LIGHT[k % len(LIGHT)] for k in idx],
                    symbol="circle", line=dict(width=1, color="white"),
                    opacity=0.95),
        hoverinfo="skip",
    ))

# ----------------------------------------------------------------------
# 3. 挂饰彩球粒子（金属亮点）
# ----------------------------------------------------------------------
bx, by, bz, bc = [], [], [], []
for radius, z0, z1 in LAYERS:
    n = 34
    theta = rng.uniform(0, 2 * np.pi, n)
    frac = rng.uniform(0.15, 0.95, n)
    rr = radius * (1 - frac) * 0.96
    bx.extend(rr * np.cos(theta))
    by.extend(rr * np.sin(theta))
    bz.extend(z0 + (z1 - z0) * frac)
    bc.extend([ORNAMENT[k % len(ORNAMENT)] for k in range(n)])

fig.add_trace(go.Scatter3d(
    x=bx, y=by, z=bz, mode="markers",
    marker=dict(size=11, color=bc, symbol="circle",
                line=dict(width=1.5, color="rgba(255,255,255,0.9)"),
                opacity=0.98),
    hoverinfo="skip", name="挂饰",
))

# ----------------------------------------------------------------------
# 4. 树顶星芒：中心亮星 + 向外辐射的粒子光芒
# ----------------------------------------------------------------------
star_z = 5.30
fig.add_trace(go.Scatter3d(
    x=[0], y=[0], z=[star_z], mode="markers",
    marker=dict(size=26, color="#ffe66d", opacity=1.0,
                line=dict(width=2, color="white")),
    hoverinfo="skip",
))
# 八向光芒粒子
for k in range(8):
    ang = k * np.pi / 4
    dist = np.linspace(0.1, 0.55, 12)
    fig.add_trace(go.Scatter3d(
        x=dist * np.cos(ang), y=dist * np.sin(ang),
        z=star_z + rng.uniform(-0.05, 0.05, 12),
        mode="markers",
        marker=dict(size=np.linspace(8, 2, 12), color="#ffd60a",
                     opacity=0.8, symbol="circle"),
        hoverinfo="skip",
    ))

# ----------------------------------------------------------------------
# 5. 环绕星尘：两圈螺旋上升的漂浮光粒
# ----------------------------------------------------------------------
dust_n = 320
dust_theta = rng.uniform(0, 4 * np.pi, dust_n)
dust_r = rng.uniform(2.1, 3.4, dust_n)
dust_x = dust_r * np.cos(dust_theta)
dust_y = dust_r * np.sin(dust_theta)
dust_z = rng.uniform(0.3, 5.6, dust_n)
dust_c = rng.choice(LIGHT, dust_n)
fig.add_trace(go.Scatter3d(
    x=dust_x, y=dust_y, z=dust_z, mode="markers",
    marker=dict(size=5, color=dust_c, opacity=0.7, symbol="circle"),
    hoverinfo="skip", name="星尘",
))

# ----------------------------------------------------------------------
# 6. 飘落雪花（白色粒子，半径更大一圈）
# ----------------------------------------------------------------------
snow_n = 260
snow_theta = rng.uniform(0, 2 * np.pi, snow_n)
snow_r = rng.uniform(2.6, 5.0, snow_n)
sx = snow_r * np.cos(snow_theta)
sy = snow_r * np.sin(snow_theta)
sz = rng.uniform(0.1, 6.4, snow_n)
fig.add_trace(go.Scatter3d(
    x=sx, y=sy, z=sz, mode="markers",
    marker=dict(size=4, color="white", opacity=0.85, symbol="circle"),
    hoverinfo="skip", name="雪花",
))

# 地面雪圈粒子
ground = np.linspace(0, 2 * np.pi, 100)
fig.add_trace(go.Scatter3d(
    x=3.4 * np.cos(ground), y=3.4 * np.sin(ground),
    z=np.zeros_like(ground),
    mode="lines", line=dict(color="rgba(255,255,255,0.45)", width=2),
    hoverinfo="skip",
))

# ----------------------------------------------------------------------
# 7. 礼物盒粒子（彩色方块用粒子堆出）
# ----------------------------------------------------------------------
gifts = [
    (-1.45, -0.5, 0.36, "#ff2d55"),
    (1.35, -0.6, 0.32, "#5ac8fa"),
    (-0.6, 1.35, 0.30, "#ffd60a"),
    (1.05, 1.15, 0.26, "#af52de"),
]
for gx, gy, gs, gc in gifts:
    gx_n = 120
    gx_ = rng.uniform(gx - gs, gx + gs, gx_n)
    gy_ = rng.uniform(gy - gs, gy + gs, gx_n)
    gz_ = rng.uniform(0.0, gs * 1.7, gx_n)
    fig.add_trace(go.Scatter3d(
        x=gx_, y=gy_, z=gz_, mode="markers",
        marker=dict(size=6, color=gc, opacity=0.9, symbol="circle"),
        hoverinfo="skip",
    ))
    # 白色丝带十字
    fig.add_trace(go.Scatter3d(
        x=[gx - gs, gx + gs], y=[gy, gy], z=[gs * 1.72, gs * 1.72],
        mode="lines", line=dict(color="white", width=4), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter3d(
        x=[gx, gx], y=[gy - gs, gy + gs], z=[gs * 1.72, gs * 1.72],
        mode="lines", line=dict(color="white", width=4), hoverinfo="skip",
    ))

# ----------------------------------------------------------------------
# 8. 动画：24 帧环绕旋转 + 镜头轻微俯仰
# ----------------------------------------------------------------------
frames = []
N = 24
for f in range(N):
    angle = f * 360 / N
    frames.append(go.Frame(layout=go.Layout(scene_camera=dict(
        eye=dict(x=3.8 * np.cos(np.radians(angle)),
                 y=3.8 * np.sin(np.radians(angle)),
                 z=2.5 + 0.3 * np.sin(np.radians(angle * 2))),
        center=dict(x=0, y=0, z=2.5),
        up=dict(x=0, y=0, z=1),
    ))))
fig.frames = frames

# ----------------------------------------------------------------------
# 9. 样式
# ----------------------------------------------------------------------
fig.update_layout(
    title=dict(
        text="✨  粒子动态 3D 圣诞树  ·  Merry Christmas 2026  🎄",
        font=dict(size=24, color="#7df9ff", family="Arial Black"),
        x=0.5,
    ),
    scene=dict(
        xaxis=dict(visible=False, range=[-5.2, 5.2]),
        yaxis=dict(visible=False, range=[-5.2, 5.2]),
        zaxis=dict(visible=False, range=[0, 6.6]),
        aspectmode="cube",
        bgcolor="#03040f",
        camera=dict(eye=dict(x=3.8, y=3.8, z=2.5)),
    ),
    paper_bgcolor="#03040f",
    showlegend=False,
    margin=dict(l=0, r=0, t=60, b=0),
    updatemenus=[dict(
        type="buttons", showactive=False,
        buttons=[
            dict(label="▶ 旋转播放", method="animate",
                 args=[None, dict(frame=dict(duration=70, redraw=True),
                                  fromcurrent=True, mode="immediate")]),
            dict(label="⏸ 暂停", method="animate",
                 args=[[None], dict(frame=dict(duration=0), mode="immediate")]),
        ],
        x=0.02, y=0.05,
    )],
)

OUT = "christmas_tree_particles.html"
fig.write_html(OUT, auto_play=True)
print(f"✅ 已生成: {OUT}")
