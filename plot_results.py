"""
Lab1 实验报告图表生成脚本
运行方式: python plot_results.py
依赖: matplotlib, numpy
安装: pip install matplotlib numpy
生成的图片保存在 ./images/ 目录下
"""

import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import os

# 设置字体（支持中文）
matplotlib.rcParams['font.family'] = 'DejaVu Sans'
matplotlib.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

os.makedirs('./images', exist_ok=True)

# ============================================================
# 数据定义
# ============================================================

# --- Task I: 矩阵内积 ---
ns_matrix = [64, 128, 256, 512, 1024, 2048, 4096]

# O0 编译
naive_O0    = [0,      0.142714, 0.774,  5.427,  15.727, 78.748,  423.658]
opt_O0      = [0,      0,        0.339,  1.004,  5.010,  18.456,  82.372]

# O2 编译
naive_O2    = [0,      0,        0,      2.030,  13.523, 55.389,  365.441]
opt_O2      = [0,      0,        0,      0.993,  0.998,  4.988,   25.068]

# 进阶: O0 unroll4
unroll_O0   = [0.143,  0.503,    0.999,  1.509,  3.001,  13.727,  54.662]
# 进阶: O2 unroll4
unroll_O2   = [0,      0,        0,      0,      0.991,  6.157,   21.982]

# speedup (只取有效数据点, n>=512 for O0, n>=512 for O2)
speedup_O0 = [s/o if o > 0 else 0 for s, o in zip(naive_O0, opt_O0)]
speedup_O2 = [s/o if o > 0 else 0 for s, o in zip(naive_O2, opt_O2)]

# --- Task II: n个数求和 ---
ns_sum = [1024, 4096, 16384, 65536, 262144, 1048576, 4194304, 16777216]
ns_sum_label = ['1K', '4K', '16K', '64K', '256K', '1M', '4M', '16M']

# O0
naive_sum_O0  = [6.360,   28.409,  107.828, 426.859,  1585.44,  6696.75,  28412,   106975]
way2_O0       = [3.216,   12.228,   54.875, 219.578,   821.625,  3623.75,  14351,    57224]
way4_O0       = [2.090,    8.331,   29.422,  93.906,   374.875,  1968.5,   10501,    34457]
rec_O0        = [5.686,   20.009,   66.578, 423.906,  1256.0,   6996.25,  31790,    95807]

# O2
naive_sum_O2  = [1.535,    6.450,   25.871, 102.281,   388.562,  1663.0,   6893,    26458]
way2_O2       = [0.760,    2.933,   12.094,  53.594,   221.438,  1010.5,   4367,    21089]
way4_O2       = [0.241,    2.513,   11.336,  47.172,   212.125,   943.25,  4115,    20698]
rec_O2        = [1.221,    6.964,   25.535, 228.094,   795.625,  3792.0,  15104,    78181]

# O3
naive_sum_O3  = [1.469,    5.957,   26.902, 126.953,   507.875,  1729.0,   6993,    27643]
way2_O3       = [0.900,    3.440,   12.613,  51.984,   284.812,  1263.0,   3999,    20507]
way4_O3       = [0.491,    1.957,   13.785,  51.594,   312.562,  1190.0,   3996,    18321]
rec_O3        = [1.249,    8.342,   28.816, 337.188,  1293.12,   3825.5,  14549,    63126]

# 进阶: unroll 对比 (O0)
ns_adv = [1024, 16384, 262144, 4194304, 16777216]
ns_adv_label = ['1K', '16K', '256K', '4M', '16M']
naive_adv_O0  = [6.337,  90.348, 1533.25, 25715,  101775]
way2_adv_O0   = [3.243,  45.262,  828.81, 12922,   64854]
way4_adv_O0   = [1.599,  29.492,  375.69,  7171,   34321]
way8_adv_O0   = [1.340,  21.641,  375.38,  6530,   26063]
tmpl_adv_O0   = [3.903,  59.926,  948.75, 15619,   60915]

naive_adv_O2  = [1.463,  37.273,  599.25,  8546,   28064]
way2_adv_O2   = [0.617,  15.609,  346.56,  4013,   19554]
way4_adv_O2   = [0.488,  12.754,  126.19,  4027,   18074]
way8_adv_O2   = [0.244,   8.250,  251.75,  3529,   23079]
tmpl_adv_O2   = [0.488,   7.789,  283.63,  3528,   23654]

# cache 大小参考线 (字节)
# i9-13900H: L2=11776KB, L3=24576KB
# double=8字节, n*n矩阵 = 8*n*n 字节
# n=128 -> 128KB
# n=512 -> 2MB (超L2需要更大n, L2=11.5MB, n=1200左右超L2)
# n=4096 -> 128MB 超L3

# ============================================================
# 图1: Task I - 绝对时间对比 (O0 vs O2)
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# 只取非零有效数据
valid_idx_O0 = [i for i, (n, o) in enumerate(zip(naive_O0, opt_O0)) if n > 0 and o > 0]
valid_idx_O2 = [i for i, (n, o) in enumerate(zip(naive_O2, opt_O2)) if n > 0 and o > 0]

ax = axes[0]
ns_v = [ns_matrix[i] for i in valid_idx_O0]
ax.plot(ns_v, [naive_O0[i] for i in valid_idx_O0], 'o-', color='#E74C3C', label='Naive (col-major)', linewidth=2, markersize=6)
ax.plot(ns_v, [opt_O0[i]   for i in valid_idx_O0], 's-', color='#2980B9', label='Optimized (row-major)', linewidth=2, markersize=6)
ax.set_xlabel('Matrix size n', fontsize=12)
ax.set_ylabel('Time (ms)', fontsize=12)
ax.set_title('Task I: Execution Time (-O0)', fontsize=13)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_yscale('log')

ax = axes[1]
ns_v2 = [ns_matrix[i] for i in valid_idx_O2]
ax.plot(ns_v2, [naive_O2[i] for i in valid_idx_O2], 'o-', color='#E74C3C', label='Naive (col-major)', linewidth=2, markersize=6)
ax.plot(ns_v2, [opt_O2[i]   for i in valid_idx_O2], 's-', color='#2980B9', label='Optimized (row-major)', linewidth=2, markersize=6)
ax.set_xlabel('Matrix size n', fontsize=12)
ax.set_ylabel('Time (ms)', fontsize=12)
ax.set_title('Task I: Execution Time (-O2)', fontsize=13)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_yscale('log')

plt.tight_layout()
plt.savefig('./images/task1_time.pdf', bbox_inches='tight')
plt.savefig('./images/task1_time.png', bbox_inches='tight')
plt.close()
print("Saved: task1_time")

# ============================================================
# 图2: Task I - 加速比对比
# ============================================================
fig, ax = plt.subplots(figsize=(8, 5))

valid_O0 = [(ns_matrix[i], speedup_O0[i]) for i in range(len(ns_matrix)) if speedup_O0[i] > 0]
valid_O2 = [(ns_matrix[i], speedup_O2[i]) for i in range(len(ns_matrix)) if speedup_O2[i] > 0]

ax.plot([x[0] for x in valid_O0], [x[1] for x in valid_O0],
        'o-', color='#E67E22', label='Speedup (-O0)', linewidth=2, markersize=7)
ax.plot([x[0] for x in valid_O2], [x[1] for x in valid_O2],
        's-', color='#8E44AD', label='Speedup (-O2)', linewidth=2, markersize=7)

# 标注L3 cache边界 n≈1750 (L3=24576KB, n*n*8=24576*1024 -> n≈1755)
ax.axvline(x=1755, color='gray', linestyle='--', alpha=0.7, label='~L3 boundary (n≈1755)')
ax.axhline(y=1, color='black', linestyle=':', alpha=0.5)

ax.set_xlabel('Matrix size n', fontsize=12)
ax.set_ylabel('Speedup (Naive / Optimized)', fontsize=12)
ax.set_title('Task I: Speedup of Cache-Optimized Algorithm', fontsize=13)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('./images/task1_speedup.pdf', bbox_inches='tight')
plt.savefig('./images/task1_speedup.png', bbox_inches='tight')
plt.close()
print("Saved: task1_speedup")

# ============================================================
# 图3: Task I 进阶 - 循环展开对比
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

colors = ['#E74C3C', '#2980B9', '#27AE60', '#E67E22', '#8E44AD']

for ax, (naive_d, w2, w4, w8, tmpl, title) in zip(axes, [
    (naive_adv_O0, way2_adv_O0, way4_adv_O0, way8_adv_O0, tmpl_adv_O0, 'Unroll Comparison (-O0)'),
    (naive_adv_O2, way2_adv_O2, way4_adv_O2, way8_adv_O2, tmpl_adv_O2, 'Unroll Comparison (-O2)'),
]):
    x = np.arange(len(ns_adv_label))
    width = 0.15
    ax.bar(x - 2*width, naive_d, width, label='Naive',       color=colors[0], alpha=0.85)
    ax.bar(x - 1*width, w2,      width, label='2-way',       color=colors[1], alpha=0.85)
    ax.bar(x + 0*width, w4,      width, label='4-way',       color=colors[2], alpha=0.85)
    ax.bar(x + 1*width, w8,      width, label='8-way',       color=colors[3], alpha=0.85)
    ax.bar(x + 2*width, tmpl,    width, label='Template-16', color=colors[4], alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(ns_adv_label)
    ax.set_xlabel('Array size n', fontsize=11)
    ax.set_ylabel('Time (us)', fontsize=11)
    ax.set_title(title, fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_yscale('log')

plt.tight_layout()
plt.savefig('./images/task2_unroll.pdf', bbox_inches='tight')
plt.savefig('./images/task2_unroll.png', bbox_inches='tight')
plt.close()
print("Saved: task2_unroll")

# ============================================================
# 图4: Task II - 各算法绝对时间对比 (3个优化级别)
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, (naive_d, w2, w4, rec, title) in zip(axes, [
    (naive_sum_O0, way2_O0, way4_O0, rec_O0, 'Sum Algorithms (-O0)'),
    (naive_sum_O2, way2_O2, way4_O2, rec_O2, 'Sum Algorithms (-O2)'),
    (naive_sum_O3, way2_O3, way4_O3, rec_O3, 'Sum Algorithms (-O3)'),
]):
    ax.plot(ns_sum_label, naive_d, 'o-', color='#E74C3C', label='Naive',     linewidth=2, markersize=5)
    ax.plot(ns_sum_label, w2,      's-', color='#2980B9', label='2-way',     linewidth=2, markersize=5)
    ax.plot(ns_sum_label, w4,      '^-', color='#27AE60', label='4-way',     linewidth=2, markersize=5)
    ax.plot(ns_sum_label, rec,     'D-', color='#E67E22', label='Recursive', linewidth=2, markersize=5)
    ax.set_xlabel('Array size n', fontsize=11)
    ax.set_ylabel('Time (us)', fontsize=11)
    ax.set_title(title, fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')
    ax.tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig('./images/task2_time.pdf', bbox_inches='tight')
plt.savefig('./images/task2_time.png', bbox_inches='tight')
plt.close()
print("Saved: task2_time")

# ============================================================
# 图5: Task II - 加速比热力图
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(15, 4))

algos = ['2-way', '4-way', 'Recursive']
for ax, (w2, w4, rec, naive_d, title) in zip(axes, [
    (way2_O0, way4_O0, rec_O0, naive_sum_O0, 'Speedup vs Naive (-O0)'),
    (way2_O2, way4_O2, rec_O2, naive_sum_O2, 'Speedup vs Naive (-O2)'),
    (way2_O3, way4_O3, rec_O3, naive_sum_O3, 'Speedup vs Naive (-O3)'),
]):
    speedup_2   = [n/o if o > 0 else 0 for n, o in zip(naive_d, w2)]
    speedup_4   = [n/o if o > 0 else 0 for n, o in zip(naive_d, w4)]
    speedup_rec = [n/o if o > 0 else 0 for n, o in zip(naive_d, rec)]

    data = np.array([speedup_2, speedup_4, speedup_rec])
    im = ax.imshow(data, aspect='auto', cmap='RdYlGn', vmin=0.5, vmax=7)
    ax.set_xticks(range(len(ns_sum_label)))
    ax.set_xticklabels(ns_sum_label, rotation=30, fontsize=8)
    ax.set_yticks(range(len(algos)))
    ax.set_yticklabels(algos, fontsize=10)
    ax.set_title(title, fontsize=11)

    for i in range(len(algos)):
        for j in range(len(ns_sum_label)):
            val = data[i, j]
            ax.text(j, i, f'{val:.1f}', ha='center', va='center',
                    fontsize=7, color='black' if 1 < val < 5 else 'white')

    plt.colorbar(im, ax=ax, shrink=0.8)

plt.tight_layout()
plt.savefig('./images/task2_speedup_heatmap.pdf', bbox_inches='tight')
plt.savefig('./images/task2_speedup_heatmap.png', bbox_inches='tight')
plt.close()
print("Saved: task2_speedup_heatmap")

# ============================================================
# 图6: Task II - 编译优化级别对naive算法的影响
# ============================================================
fig, ax = plt.subplots(figsize=(9, 5))

ax.plot(ns_sum_label, naive_sum_O0, 'o-', color='#E74C3C', label='Naive -O0', linewidth=2, markersize=6)
ax.plot(ns_sum_label, naive_sum_O2, 's-', color='#2980B9', label='Naive -O2', linewidth=2, markersize=6)
ax.plot(ns_sum_label, naive_sum_O3, '^-', color='#27AE60', label='Naive -O3', linewidth=2, markersize=6)
ax.plot(ns_sum_label, way4_O0,      'o--', color='#E67E22', label='4-way -O0', linewidth=1.5, markersize=5, alpha=0.8)
ax.plot(ns_sum_label, way4_O2,      's--', color='#8E44AD', label='4-way -O2', linewidth=1.5, markersize=5, alpha=0.8)
ax.plot(ns_sum_label, way4_O3,      '^--', color='#1ABC9C', label='4-way -O3', linewidth=1.5, markersize=5, alpha=0.8)

ax.set_xlabel('Array size n', fontsize=12)
ax.set_ylabel('Time (us)', fontsize=12)
ax.set_title('Effect of Compiler Optimization Level on Sum Algorithms', fontsize=12)
ax.legend(fontsize=9, ncol=2)
ax.grid(True, alpha=0.3)
ax.set_yscale('log')
ax.tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig('./images/task2_compiler_opt.pdf', bbox_inches='tight')
plt.savefig('./images/task2_compiler_opt.png', bbox_inches='tight')
plt.close()
print("Saved: task2_compiler_opt")

# ============================================================
# 图7: Task I 进阶 - 矩阵算法三种方案对比
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

ns_madv = [64, 128, 256, 512, 1024, 2048, 4096]
# O0数据
naive_ma_O0  = [0,     0,      1.001,  3.000,  12.040, 57.730,  398.447]
opt_ma_O0    = [0,     0,      0,      1.001,   4.507, 15.540,   67.515]
unrl_ma_O0   = [0.143, 0.503,  0.999,  1.509,   3.001, 13.727,   54.662]
# O2数据
naive_ma_O2  = [0,     0,      0,      2.345,  20.099, 51.241,  377.483]
opt_ma_O2    = [0,     0,      0,      0,       1.021,  5.995,   24.663]
unrl_ma_O2   = [0,     0,      0,      0,       0.991,  6.157,   21.982]

valid_O0_m = [i for i in range(len(ns_madv))
              if naive_ma_O0[i] > 0 and opt_ma_O0[i] > 0 and unrl_ma_O0[i] > 0]
valid_O2_m = [i for i in range(len(ns_madv))
              if naive_ma_O2[i] > 0 and opt_ma_O2[i] > 0 and unrl_ma_O2[i] > 0]

for ax, valid, naive_d, opt_d, unrl_d, title in [
    (axes[0], valid_O0_m, naive_ma_O0, opt_ma_O0, unrl_ma_O0, 'Matrix Dot: 3 Algorithms (-O0)'),
    (axes[1], valid_O2_m, naive_ma_O2, opt_ma_O2, unrl_ma_O2, 'Matrix Dot: 3 Algorithms (-O2)'),
]:
    ns_v = [ns_madv[i] for i in valid]
    ax.plot(ns_v, [naive_d[i] for i in valid], 'o-', color='#E74C3C',
            label='Naive (col-major)', linewidth=2, markersize=7)
    ax.plot(ns_v, [opt_d[i]   for i in valid], 's-', color='#2980B9',
            label='Optimized (row-major)', linewidth=2, markersize=7)
    ax.plot(ns_v, [unrl_d[i]  for i in valid], '^-', color='#27AE60',
            label='Opt + Unroll-4', linewidth=2, markersize=7)
    ax.set_xlabel('Matrix size n', fontsize=12)
    ax.set_ylabel('Time (ms)', fontsize=12)
    ax.set_title(title, fontsize=12)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')

plt.tight_layout()
plt.savefig('./images/task1_advanced.pdf', bbox_inches='tight')
plt.savefig('./images/task1_advanced.png', bbox_inches='tight')
plt.close()
print("Saved: task1_advanced")

print("\nAll figures saved to ./images/")
print("Files: task1_time, task1_speedup, task1_advanced,")
print("       task2_time, task2_unroll, task2_speedup_heatmap, task2_compiler_opt")