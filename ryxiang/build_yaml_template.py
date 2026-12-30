#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从生成的 cfg/ryxiang_Clash.ini 生成 mihomo 原生 YAML 模板（手机端直用）。

产物：ryxiang/ryxiang_mobile.yaml

为什么需要它：
  ClashBox 等手机端内置的 INI 转换器是简化版——不支持 subconverter 的
  正则组语法（地区组全部丢失），还会生成非法的 \\uXXXX 转义导致整个
  YAML 解析失败（内核报 invalid Unicode character escape code）。
  本模板直接用 mihomo 原生机制表达同一套定制：
    * 地区组 -> url-test 组的 filter 字段（Go regexp，INI 正则原样可用）
    * .* 兜底 -> include-all: true
    * 订阅 -> proxy-providers（用户填机场订阅 URL）
    * 规则 -> GEOSITE / GEOIP / RULE-SET + rule-providers（.mrs/.yaml 原生支持）
  与 OpenClash 覆写模块、Clash Verge 全局脚本同一套内核机制，已验证。

使用（ClashBox）：
  1. 配置中心导入本 YAML 的加速链接（或下载后本地导入）；
  2. 编辑该配置源码，把 proxy-providers 里 url 的占位符换成机场订阅链接；
  3. 启动。若节点全 TIMEOUT，按官方 FAQ 打开「覆写 DNS」后重启。

运行： python3 ryxiang/build_yaml_template.py
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "cfg" / "ryxiang_Clash.ini"
OUT = ROOT / "ryxiang" / "ryxiang_mobile.yaml"


class BuildError(Exception):
    pass


def parse_ruleset(line: str):
    """ruleset=组,规则 -> (组, 规则) 中的规则部分。"""
    parts = line.split("=", 1)[1].split(",")
    return parts[0].strip(), [p.strip() for p in parts[1:]]


def rule_to_yaml_rule(target: str, rule: list) -> tuple[str | None, str]:
    """把 INI 规则转成 (rule-provider定义, mihomo rule 行)。内联规则返回 (None, 行)。"""
    kind = rule[0]
    if kind.startswith("[]"):
        g = kind[2:]
        args = rule[1:]
        if g in ("GEOIP", "GEOSITE"):
            rule_str = f"{g},{args[0]},{target}"
            extra = ",".join(args[1:])
            if extra:
                rule_str += "," + extra
            return None, rule_str
        if g == "FINAL":
            return None, f"MATCH,{target}"
        raise BuildError(f"未知内联规则类型：{g}")
    if kind.startswith("clash-domain:"):
        url = kind[len("clash-domain:"):]
        name = "rx_" + url.rsplit("/", 1)[-1].split(".")[0]
        return (name, url, "domain", "mrs"), f"RULE-SET,{name},{target}"
    if kind.startswith("clash-classic:"):
        url = kind[len("clash-classic:"):]
        name = "rx_" + url.rsplit("/", 1)[-1].split(".")[0]
        return (name, url, "classical", "yaml"), f"RULE-SET,{name},{target}"
    raise BuildError(f"未知 ruleset 类型：{line[:80]}")


def parse_group(line: str):
    f = line.rstrip("\n").split("`")
    return f[0].split("=", 1)[1], f[1], f[2:]


def fmt_group(name: str, gtype: str, members: list, variant_url: str | None, params: str | None) -> str:
    out = [f"  - name: '{name}'", f"    type: {gtype}"]
    refs = []
    tail_all = False
    regex_parts = []
    for m in members:
        if m.startswith("[]"):
            refs.append(m[2:])
        elif m == ".*":
            tail_all = True
        elif m.startswith("http://") or m.startswith("https://"):
            # select 组尾部的测速 URL（上游写法）
            if variant_url is None:
                variant_url = m
        else:
            # 正则成员：url-test/fallback 组的 filter（末两位是 url/params）
            regex_parts.append(m)
    if refs:
        out.append("    proxies:")
        out.extend(f"      - '{r}'" for r in refs)
    if tail_all:
        out.append("    include-all: true")
    if regex_parts:
        # filter 组必须配 include-all（否则内核报 'use' or 'proxies' missing）
        out.append("    include-all: true")
        out.append(f"    filter: '{regex_parts[0]}'")
    if variant_url:
        out.append(f"    url: '{variant_url}'")
        if params:
            seg = params.split(",")
            if seg and seg[0].isdigit():
                out.append(f"    interval: {seg[0]}")
            if len(seg) >= 3 and seg[2].isdigit():
                out.append(f"    tolerance: {seg[2]}")
        out.append("    lazy: true")
    return "\n".join(out)


def build() -> pathlib.Path:
    if not SRC.exists():
        raise BuildError(f"缺少 {SRC}")
    rules = []            # mihomo rules 行
    providers = []        # (name, url, behavior, format)
    group_lines = []      # 每组的 YAML 文本
    group_names = []
    group_refs = {}       # name -> 引用的组集合（自检用）
    group_targets = set() # 出现在 rules 里的组

    for line in SRC.read_text(encoding="utf-8").splitlines():
        if line.startswith("ruleset="):
            target, r = parse_ruleset(line)
            group_targets.add(target)
            prov, rule = rule_to_yaml_rule(target, r)
            if prov:
                providers.append(prov)
            rules.append(rule)
        elif line.startswith("custom_proxy_group="):
            name, gtype, rest = parse_group(line)
            if name in group_names:
                raise BuildError(f"重复策略组：{name}")
            group_names.append(name)
            if gtype in ("url-test", "fallback"):
                url = rest[-2] if len(rest) >= 2 else None
                params = rest[-1] if len(rest) >= 2 else None
                members = rest[:-2]
            else:
                url, params = None, None
                members = rest
            group_refs[name] = {m[2:] for m in members if m.startswith("[]")}
            group_lines.append(fmt_group(name, gtype, members, url, params))

    # ---- 自检 ----
    yml_names = set(group_names)
    for g, refs in group_refs.items():
        miss = [r for r in refs if r not in yml_names and r != "DIRECT"]
        if miss:
            raise BuildError(f"组 {g} 引用了不存在的组：{miss}")
    for t in group_targets:
        if t not in yml_names:
            raise BuildError(f"规则目标组不存在：{t}")
    import re as _re
    import yaml as _yaml  # 仅自检用；生成物本身是手写文本

    doc = "\n".join(group_lines)
    for m in _re.finditer(r"filter: '([^']+)'", doc):
        _re.compile(m.group(1))  # 编译不过会抛异常

    # ---- 组装 ----
    prov_yaml = []
    for name, url, behavior, fmt in providers:
        prov_yaml.append(
            f"  {name}:\n"
            f"    type: http\n"
            f"    url: '{url}'\n"
            f"    path: ./providers/{name}.{('yaml' if fmt == 'yaml' else 'mrs')}\n"
            f"    interval: 28800\n"
            f"    behavior: {behavior}\n"
            f"    format: {fmt}\n"
            f"    proxy: DIRECT"
        )
    prov_block = "rule-providers:\n" + "\n".join(prov_yaml) if prov_yaml else ""

    header = f"""# ryxiang 手机端模板（mihomo 原生 YAML，由 ryxiang/build_yaml_template.py 自动生成，勿手改）
# 与 cfg/ryxiang_Clash.ini 同源同步（每日自动更新）。
#
# 使用：ClashBox/CMFA 导入本文件后，编辑下方 proxy-providers 的 url，
#      把「【在这里填入你的机场订阅链接】」换成自己的订阅地址。
# 节点来源走 proxy-providers，策略组用 filter/include-all 自动收节点，
# 不依赖客户端内置的订阅转换器。

mixed-port: 7890
allow-lan: false
mode: rule
log-level: info
unified-delay: true
tcp-concurrent: true
geodata-mode: true
geo-auto-update: true
geo-update-interval: 24
geox-url:
  geoip: 'https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/geoip.dat'
  geosite: 'https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/geosite.dat'
  mmdb: 'https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/country.mmdb'
  asn: 'https://testingcf.jsdelivr.net/gh/MetaCubeX/meta-rules-dat@release/ASN.mmdb'

profile:
  store-selected: true

dns:
  enable: true
  ipv6: false
  enhanced-mode: fake-ip
  fake-ip-range: 198.18.0.1/16
  fake-ip-filter:
    - '+.lan'
    - '+.local'
    - '+.msftconnecttest.com'
    - '+.msftncsi.com'
    - '+.stun.*.*'
    - '+.stun.*.*.*'
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  nameserver:
    - 'https://223.5.5.5/dns-query'
    - 'https://doh.pub/dns-query'
  fallback:
    - 'https://1.1.1.1/dns-query'
    - 'https://8.8.8.8/dns-query'
  fallback-filter:
    geoip: true
    geoip-code: CN
    ipcidr:
      - 240.0.0.0/4
"""

    provider_sub = """proxy-providers:
  机场订阅:
    type: http
    url: '【在这里填入你的机场订阅链接】'
    path: ./providers/subscription.yaml
    interval: 86400
    proxy: DIRECT
    health-check:
      enable: true
      url: 'https://www.gstatic.com/generate_204'
      interval: 600
"""

    blocks = [header, provider_sub]
    if prov_block:
        blocks.append(prov_block)
    blocks.append("proxy-groups:\n" + "\n\n".join(group_lines))
    blocks.append("rules:\n" + "\n".join(f"  - {r}" for r in rules))

    out_text = "\n\n".join(blocks) + "\n"
    _yaml.safe_load(out_text)  # 最终自检：整份 YAML 必须可解析

    OUT.write_text(out_text, encoding="utf-8", newline="\n")
    print(
        "已生成 %s（rules %d 条 / 组 %d / providers %d）"
        % (OUT.relative_to(ROOT), len(rules), len(group_names), len(providers))
    )
    return OUT


def main() -> int:
    try:
        build()
    except BuildError as e:
        print("生成失败：%s" % e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
