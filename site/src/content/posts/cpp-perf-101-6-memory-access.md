---
title: "识别性能瓶颈之内存访问"
series: "C++高性能101"
issue: 6
latin: "C++"
date: 2026-07-05
summary: "CPU 早就不是瓶颈了——大多数“慢”的现代 C++ 程序，慢在等内存。本篇讲怎么把内存访问从直觉判断变成可测量的结论。"
draft: false
---

> 这是一篇占位示例文章，用于验证站点骨架与设计系统。正式内容从 Obsidian vault 定稿后手动复制进来（spec §6）。

## 先把结论摆前面

现代 CPU 一个周期能做的算术运算，远多于它能从主存取回的数据。当你的热点循环“看起来在算数”，它大概率**在等内存**。判断一段代码快不快，先问三件事：

1. 数据在 cache 里的概率有多大？
2. 访问模式是顺序的还是跳跃的？
3. 每次 `cache miss` 的代价，摊到每个元素上是多少？

## 一个能测量的例子

考虑对一个 `struct` 数组求和。字段布局决定了你实际拖回 cache 的字节数：

```cpp
struct Particle {   // 64 bytes — 正好一个 cache line
    double x, y, z;
    double vx, vy, vz;
    uint64_t id;
    uint64_t flags;
};

double sum_x(const std::vector<Particle>& ps) {
    double s = 0;
    for (const auto& p : ps) s += p.x;   // 只用 8 字节，却拖回 64 字节
    return s;
}
```

只读 `x`，却为每个元素付了整条 cache line 的带宽。这就是 **AoS（array of structs）** 的代价。换成 **SoA**，`x` 连续排布，带宽利用率立刻变成 8×。

## 不要猜，去测

用 `perf stat` 看 `cache-misses` 和 `LLC-load-misses`，而不是盯着 CPU 占用率：

```
perf stat -e cache-references,cache-misses ./bench
```

如果 miss 率高而 IPC 低，`200+ 周期` 的主存延迟就是你的瓶颈——优化方向是**布局**和**预取**，不是把循环体写得更“聪明”。

---

下一篇 `#7`：预取（prefetch）到底什么时候有用，什么时候是自欺欺人。
