#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ip6_random_arpa.py
交互式工具：输入 /48 或 /64 前缀并随机生成 ip6.arpa 名称。
行为：
 - 前缀输入错误时回到前缀输入提示（可重复输入）
 - 数量输入错误时回到数量选择提示（可重复输入）
 - 生成后立即询问是否保存：y 保存并退出；n 直接退出
"""

import ipaddress, random, sys, os

VALID_CHOICES = {"1", "2", "3", "4", "5", "10", "20"}
HEX_DIGITS = "0123456789abcdef"
rand = random.SystemRandom()

def normalize_prefix(inp: str):
    s = inp.strip()
    if "/" not in s:
        raise ValueError("请带上前缀长度，例如 /64 或 /48。")
    addr_part, mask_part = s.rsplit("/", 1)
    addr_part_clean = "".join(addr_part.split())
    clean = addr_part_clean + "/" + mask_part
    net = ipaddress.IPv6Network(clean, strict=False)
    if net.prefixlen not in (48, 64):
        raise ValueError("仅支持 /48 或 /64 前缀。")
    nibble_count = net.prefixlen // 4
    return net, nibble_count

def network_prefix_hex(net: ipaddress.IPv6Network):
    return net.network_address.exploded.replace(":", "").lower()

def make_zone_name_from_prefix_hex(prefix_hex: str, nibble_count: int) -> str:
    left = prefix_hex[:nibble_count]
    rev = list(left[::-1])
    return ".".join(rev) + ".ip6.arpa"

def make_random_child(prefix_hex: str, nibble_count: int, extra_nibbles: int):
    rand_suffix = "".join(rand.choice(HEX_DIGITS) for _ in range(extra_nibbles))
    composed = prefix_hex[:nibble_count] + rand_suffix
    revlabels = list(composed[::-1])
    return ".".join(revlabels) + ".ip6.arpa"

def generate_list(net: ipaddress.IPv6Network, nibble_count: int, count: int):
    prefix_hex = network_prefix_hex(net)
    results = []
    seen = set()
    zone = make_zone_name_from_prefix_hex(prefix_hex, nibble_count)
    results.append(zone)
    seen.add(zone)
    need = count - 1
    if need <= 0:
        return results
    max_extra = 32 - nibble_count
    attempts = 0
    max_attempts = need * 200
    while need > 0 and attempts < max_attempts:
        attempts += 1
        extra = rand.randint(1, max_extra)
        candidate = make_random_child(prefix_hex, nibble_count, extra)
        if candidate in seen:
            continue
        seen.add(candidate)
        results.append(candidate)
        need -= 1
    if need > 0:
        print(f"警告：未能生成足够不同的条目，仍缺 {need} 条（尝试已达上限）。")
    return results

def prompt_input(prompt: str):
    try:
        return input(prompt)
    except EOFError:
        return ""

def main():
    # 循环获取合法前缀
    while True:
        print("请输入 IPv6 前缀（支持 /64 或 /48，例如：2015:390:36:25d3::/64）:")
        inp = prompt_input("> ").strip()
        try:
            net, nibble_count = normalize_prefix(inp)
            break
        except Exception as e:
            print("输入错误：", e)
            print("请重新输入。\n")
            continue

    # 循环获取合法数量选择
    while True:
        print("需要生成多少个 ip6.arpa 域名？可选值：1,2,3,4,5,10,20（输入其一并回车）：")
        choice = prompt_input("> ").strip()
        if choice in VALID_CHOICES:
            count = int(choice)
            break
        else:
            print("无效选择，请重新输入。\n")
            continue

    print("\n开始生成...\n")
    generated = generate_list(net, nibble_count, count)
    print("生成结果：")
    for g in generated:
        print(g)
    print("\n生成完成。")

    # 立即询问是否保存，y 保存并退出，n 直接退出
    while True:
        yn = prompt_input("是否保存到 IP6.ARPA.txt ? (y/n)：").strip().lower()
        if yn == "y":
            fname = "IP6.ARPA.txt"
            try:
                with open(fname, "a", encoding="utf-8") as f:
                    f.write(f"源IPV6地址: {str(net)}\n")
                    for g in generated:
                        f.write(g + "\n")
                    f.write("\n")
                print(f"已保存到当前目录的 {fname}。程序即将退出。")
            except Exception as e:
                print("保存失败：", e)
            break
        elif yn == "n":
            # 直接退出，不再等待回车
            sys.exit(0)
        else:
            print("请输入 y 或 n。")

if __name__ == "__main__":
    main()
