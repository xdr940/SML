# -*- coding: utf-8 -*-
"""
Walker 星座格架布局参数调整脚本。

依据 lattice-adj.tex 中的映射公式，将原始 Walker 星座
(轨道数 N, 每轨卫星数 M, 相位因子 F, 倾角 i)
调整为目标格架布局 (L2 / L3 / L4 / L5)。

说明:
    L1 为一般格架，无需调整（原样返回）。
    L2、L4 仅调整 F; L3、L5 同时调整 N, M, F。
    倾角 i 在所有调整中保持不变。
"""

import math


# --------------------------------------------------------------------------
# 公共辅助函数
# --------------------------------------------------------------------------
def _walker_denominator(star: bool) -> int:
    """Walker-δ 返回 1，Walker-star 返回 2。"""
    return 2 if star else 1


def _fmt(name: str, N: float, M: float, F: float, inc: float) -> str:
    """统一格式化输出。"""
    return (f"{name:<10s} -> N = {int(N):<5d} M = {int(M):<5d} "
            f"F = {int(F):<6d} i = {inc:g} deg")


def print_result(name: str, N: float, M: float, F: float, inc: float) -> None:
    print(_fmt(name, N, M, F, inc))


# --------------------------------------------------------------------------
# L1
# --------------------------------------------------------------------------
def adjust_L1(N: int, M: int, F: int, inc: float) -> tuple:
    """L1 一般格架: 不调整。"""
    print_result("L1", N, M, F, inc)
    return N, M, F, inc


# --------------------------------------------------------------------------
# L2
# --------------------------------------------------------------------------
def adjust_L2(N: int, M: int, F: int, inc: float, star: bool = False) -> tuple:
    """
    L2 矩形布局: 仅调整相位因子 F。

        Walker-δ    : F* = -|N - M cos(i)|
        Walker-star : F* = -|N - M cos(i)/2|
    """
    theta = math.radians(inc)
    if  not star and N/M < math.cos(theta):
        F_star = N - M * math.cos(theta)
    elif star and 2*N/M < math.cos(theta):
        F_star = N - M * math.cos(theta)/2
    elif not star and N/M > math.cos(theta):
        F_star =  - M * math.cos(theta)
    elif star and 2*N/M > math.cos(theta):
        F_star =  - M * math.cos(theta)/2



    N_s, M_s, F_s = int(round(N)), int(round(M)), int(round(F_star))
    print_result("L2", N_s, M_s, F_s, inc)
    return N_s, M_s, F_s, inc


# --------------------------------------------------------------------------
# L3
# --------------------------------------------------------------------------
def adjust_L3(N: int, M: int, F: int, inc: float, star: bool = False) -> tuple:
    """
    L3 正方形布局: 调整 N, M, F。

        Walker-δ    : N* = sqrt(N_M cos(i) tan(i))
        Walker-star : N* = sqrt(N_M cos(i) tan(i) / 2)
        M*         = N_M / N*
        F*         = -|(tan(i) - 1) N* / tan(i)|
    其中 N_M = N * M 为卫星总数。
    """
    theta = math.radians(inc)
    k = _walker_denominator(star)
    N_M = N * M

    base = N_M * math.cos(theta) * math.tan(theta) / k
    N_star = math.sqrt(base)
    M_star = N_M / N_star
    F_star = - N_star / math.tan(theta)

    N_s, M_s, F_s = int(round(N_star)), int(round(M_star)), int(round(F_star))
    # 保持卫星总数一致 (取整修正)
    if N_s * M_s != N_M:
        M_s = int(round(N_M / N_s))
    print_result("L3", N_s, M_s, F_s, inc)
    return N_s, M_s, F_s, inc


# --------------------------------------------------------------------------
# L4
# --------------------------------------------------------------------------
def adjust_L4(N: int, M: int, F: int, inc: float, star: bool = False) -> tuple:
    """
    L4 等腰三角形布局: 仅调整相位因子 F。

    """
    theta = math.radians(inc)
    cos_t = math.cos(theta)

    if not star:
        F_star = (N/2 - M * cos_t)
    else:
        F_star = (N  - M * cos_t)/2

    N_s, M_s, F_s = int(round(N)), int(round(M)), int(round(F_star))
    print_result("L4", N_s, M_s, F_s, inc)
    return N_s, M_s, F_s, inc


# --------------------------------------------------------------------------
# L5
# --------------------------------------------------------------------------
def adjust_L5(N: int, M: int, F: int, inc: float, star: bool = False) -> tuple:
    """
    L5 等边三角形布局: 调整 N, M, F。

        Walker-δ    : N* = sqrt(2 N_M sin(i) / sqrt(3))
        Walker-star : N* = sqrt(N_M sin(i) / sqrt(3))
        M*         = N_M / N*
        F*         = -sin(pi/3 - i) N* / sin(i)
    """
    theta = math.radians(inc)
    k = _walker_denominator(star)
    N_M = N * M

    base = (2.0 / k) * N_M * math.sin(theta) / math.sqrt(3.0)
    N_star = math.sqrt(base)
    M_star = N_M / N_star
    F_star = -math.sin(math.pi / 3 - theta) * N_star / math.sin(theta)

    N_s, M_s, F_s = int(round(N_star)), int(round(M_star)), int(round(F_star))
    if N_s * M_s != N_M:
        M_s = int(round(N_M / N_s))
    print_result("L5", N_s, M_s, F_s, inc)
    return N_s, M_s, F_s, inc


# --------------------------------------------------------------------------
# 演示
# --------------------------------------------------------------------------
if __name__ == "__main__":
    # 原始 Walker 星座参数
    conses = ['starlink', 'oneweb', 'kuiper', 'telesat']
    starlink =  (22, 72, 0, 53.0,False)
    oneweb = (12,49,0,87.9,True)
    kuiper = (17,34,0,51.9)
    telesat = (40,33,0,50.8)

    for name,cons in zip(conses,[starlink, oneweb, kuiper, telesat]):
        print(name, cons)
        adjust_L2(*cons)
        adjust_L3(*cons)
        adjust_L4(*cons)
        adjust_L5(*cons)
        print('====')
