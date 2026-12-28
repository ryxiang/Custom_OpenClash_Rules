#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""根据上游模板生成 ryxiang 自用的两份订阅转换模板。

上游文件（会被同步覆盖，不手改）：
  cfg/Custom_Clash.ini            -> cfg/ryxiang_Clash.ini
  cfg/Custom_Clash_Fallback.ini   -> cfg/ryxiang_Clash_Fallback.ini
  cfg/Custom_Clash_Full.ini       （借用 ⏬ PT站点 / 🏠 家宽节点 的定义）
  cfg/Custom_Clash_Full_Fallback.ini

在基础模板上做的改动（相对上游）：
  1. 加入 ⏬ PT站点 规则（ruleset）和策略组：
     规则放在「🛒 国外电商」之后；策略组放在「🎮 Steam」之后；
     成员照抄 Full 模板，剔除本模板里不存在的组，并把「🎯 全球直连」放到第一个。
  2. 新增两个地区策略组：🌐 其他地区（url-test，排除六大地区与家宽）、🏠 家宽节点（url-test）。
  3. 每个引用地区节点的业务组，在「🇰🇷 韩国节点」之后补上 其他地区 / 家宽节点。
  4. 去掉业务组末尾的兜底 `.*`（只保留「🚀 手动选择」的 `.*`），
     Fallback 模板里那些很长的“排除六大地区”正则模式也随之去掉。
  5. 「🇼🇸 台湾节点」改名「🇹🇼 台湾节点」（匹配正则里仍保留 🇼🇸，兼容旧命名）。
  6. 个别业务组的地区节点顺序自定义，见 REGION_ORDER。
  7. 流媒体组（Netflix/HBO/DisneyPlus/AppleTV+/PrimeVideo/Spotify/Emby）：
     🇭🇰 香港节点固定第二位（见 STREAM_HK_SECOND）。
  8. 🐟 漏网之鱼：🎯 全球直连固定第一位（见 DIRECT_FIRST_GROUPS）。
  9. （仅 Fallback）🚀 故障转移：末尾补 `.*` 全量节点兜底（见 FAILOVER_TAIL_ALL）。

运行： python3 ryxiang/build_templates.py
"""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = ROOT / "cfg"

BASE_CLASH = CFG / "Custom_Clash.ini"
BASE_FALLBACK = CFG / "Custom_Clash_Fallback.ini"
FULL_CLASH = CFG / "Custom_Clash_Full.ini"
FULL_FALLBACK = CFG / "Custom_Clash_Full_Fallback.ini"
OUT_CLASH = CFG / "ryxiang_Clash.ini"
OUT_FALLBACK = CFG / "ryxiang_Clash_Fallback.ini"

# 六大地区 url-test 组（顺序 = 基础模板里「🚀 手动选择」的顺序）
REGION_GROUPS = [
    "🇭🇰 香港节点",
    "🇺🇸 美国节点",
    "🇯🇵 日本节点",
    "🇸🇬 新加坡节点",
    "🇹🇼 台湾节点",
    "🇰🇷 韩国节点",
]

TW_OLD = "🇼🇸 台湾节点"
TW_NEW = "🇹🇼 台湾节点"

PT_GROUP = "⏬ PT站点"
OTHERS_GROUP = "🌐 其他地区"
HOME_GROUP = "🏠 家宽节点"
DIRECT_GROUP = "🎯 全球直连"
MANUAL_GROUP = "🚀 手动选择"
FAILOVER_GROUP = "🚀 故障转移"

# 流媒体组：🇭🇰 香港节点 固定第二位（其余成员相对顺序不变）
STREAM_HK_SECOND = (
    "🎥 Netflix",
    "🎥 HBO",
    "🎥 DisneyPlus",
    "🎥 AppleTV+",
    "🎥 PrimeVideo",
    "🎻 Spotify",
    "🎥 Emby",
)

# 这些组：🎯 全球直连 固定第一位
DIRECT_FIRST_GROUPS = (
    "🐟 漏网之鱼",
)

# （仅 Fallback）这个组末尾补 `.*` 全量节点兜底
FAILOVER_TAIL_ALL = (FAILOVER_GROUP,)

# 自选地区节点组顺序（没列出的业务组沿用上游基础模板顺序）
REGION_ORDER = {
    "🤖 ChatGPT": ["🇺🇸 美国节点", "🇸🇬 新加坡节点", "🇯🇵 日本节点", "🇭🇰 香港节点", "🇹🇼 台湾节点", "🇰🇷 韩国节点"],
    "🤖 AI服务": ["🇺🇸 美国节点", "🇸🇬 新加坡节点", "🇯🇵 日本节点", "🇭🇰 香港节点", "🇹🇼 台湾节点", "🇰🇷 韩国节点"],
    "📹 YouTube": ["🇭🇰 香港节点", "🇺🇸 美国节点", "🇯🇵 日本节点", "🇸🇬 新加坡节点", "🇹🇼 台湾节点", "🇰🇷 韩国节点"],
}

# 规则插入位置：放在最后一条指向「🛒 国外电商」的 ruleset 后面
RULE_AFTER_GROUP = "🛒 国外电商"
# 策略组插入位置：放在这个组后面
GROUP_AFTER_NAME = "🎮 Steam"
# 新增的 其他地区 / 家宽 组插在这个组前面
GROUP_BEFORE_NAME = DIRECT_GROUP


class BuildError(RuntimeError):
    pass


# --------------------------------------------------------------------------- #
# 读文件 / 解析
# --------------------------------------------------------------------------- #
def read_text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def split_lines(text: str):
    """按 \\n 切分，保留末尾空串（写回时用 '\\n'.join 还原）。"""
    return text.split("\n")


def parse_groups(lines):
    """返回 [(name, fields), ...]，fields 是反引号切开的整行字段（含开头的 custom_proxy_group=名字）。"""
    out = []
    for line in lines:
        if not line.startswith("custom_proxy_group="):
            continue
        fields = line.split("`")
        if len(fields) < 3:
            raise BuildError("无法解析策略组：%r" % line)
        out.append((fields[0].split("=", 1)[1], fields))
    return out


def find_group_span(lines):
    """找出所有 custom_proxy_group= 行所在的连续区间 [start, end)。"""
    start = end = None
    for i, line in enumerate(lines):
        if line.startswith("custom_proxy_group="):
            if start is None:
                start = i
            end = i + 1
    if start is None:
        raise BuildError("模板里没有找到 custom_proxy_group 行")
    for i in range(start, end):
        if not lines[i].startswith("custom_proxy_group=") and lines[i] != "":
            raise BuildError("custom_proxy_group 行不连续，第 %d 行：%r" % (i + 1, lines[i]))
    return start, end


# --------------------------------------------------------------------------- #
# 变换
# --------------------------------------------------------------------------- #
def add_pt_ruleset(lines, full_lines):
    """在「🛒 国外电商」规则后面插入 PT 站点规则（已存在就跳过）。"""
    if any(l.startswith("ruleset=" + PT_GROUP + ",") for l in lines):
        return lines
    pt_rule = next((l for l in full_lines if l.startswith("ruleset=" + PT_GROUP + ",")), None)
    if pt_rule is None:
        raise BuildError("Full 模板里没找到 PT 站点规则")
    anchor = None
    for i, l in enumerate(lines):
        if l.startswith("ruleset=") and l.split(",", 1)[0] == "ruleset=" + RULE_AFTER_GROUP:
            anchor = i
    if anchor is None:
        # 上游改了分组名：退回放在第一条「🚀 手动选择」规则之前
        for i, l in enumerate(lines):
            if l.startswith("ruleset=" + MANUAL_GROUP + ","):
                anchor = i - 1
                break
    if anchor is None:
        raise BuildError("找不到 PT 规则插入位置")
    return lines[: anchor + 1] + [pt_rule] + lines[anchor + 1 :]


def rename_taiwan(fields):
    fields = [f.replace("[]" + TW_OLD, "[]" + TW_NEW) for f in fields]
    if fields[0] == "custom_proxy_group=" + TW_OLD:
        fields[0] = "custom_proxy_group=" + TW_NEW
    return fields


def transform_group(name, fields, variant):
    """对一个业务组做改动。variant: 'clash' | 'fallback'。"""
    fields = rename_taiwan(fields)
    gtype = fields[1]
    if gtype not in ("select", "fallback"):
        return fields  # url-test 地区组不动

    body = fields[2:]

    # 4. 去掉兜底 `.*`（只留 🚀 手动选择）；去掉 Fallback 模板里的“排除六大地区”长正则
    body = [x for x in body if not (x == ".*" and name != MANUAL_GROUP)]
    body = [x for x in body if not x.startswith("(?i)^(?!")]

    # 6. 自选地区顺序
    order = REGION_ORDER.get(name)
    slots = [i for i, x in enumerate(body) if x.startswith("[]") and x[2:] in REGION_GROUPS]
    if order and slots:
        current = [body[i][2:] for i in slots]
        wanted = [g for g in order if g in current] + [g for g in current if g not in order]
        for i, g in zip(slots, wanted):
            body[i] = "[]" + g

    # 3. 在「🇰🇷 韩国节点」后面补 其他地区 / 家宽节点
    kr = "[]" + REGION_GROUPS[-1]
    if kr in body and ("[]" + OTHERS_GROUP) not in body:
        k = body.index(kr)
        body = body[: k + 1] + ["[]" + OTHERS_GROUP, "[]" + HOME_GROUP] + body[k + 1 :]

    # 9. （仅 Fallback）故障转移组末尾补 `.*`：插在测速 URL 之前（全量节点兑底）
    if variant == "fallback" and name in FAILOVER_TAIL_ALL:
        pos = next((i for i, x in enumerate(body) if not x.startswith("[]")), len(body))
        if ".*" not in body:
            body.insert(pos, ".*")

    # 7. 流媒体组：香港固定第二位
    if name in STREAM_HK_SECOND:
        hk = "[]" + REGION_GROUPS[0]
        body = [x for x in body if x != hk]
        body.insert(1 if len(body) > 1 else len(body), hk)

    # 8. 全球直连固定第一位的组
    if name in DIRECT_FIRST_GROUPS:
        d = "[]" + DIRECT_GROUP
        body = [x for x in body if x != d]
        body.insert(0, d)

    return fields[:2] + body


def make_pt_group(full_groups, defined_names, variant):
    """照抄 Full 模板的 ⏬ PT站点 组，剔除本模板没有的组，并把 🎯 全球直连放第一。"""
    src = full_groups.get(PT_GROUP)
    if not src:
        raise BuildError("Full 模板里没找到 %s 组" % PT_GROUP)
    gtype = src[1]
    refs = [x for x in src[2:] if x.startswith("[]")]
    refs = [x.replace("[]" + TW_OLD, "[]" + TW_NEW) for x in refs]
    refs = [x for x in refs if x[2:] in defined_names]
    direct = "[]" + DIRECT_GROUP
    if direct in refs:
        refs.remove(direct)
    refs.insert(0, direct)
    tail = [x for x in src[2:] if not x.startswith("[]") and x != ".*"]  # fallback 的 url / 参数
    if variant == "clash" and gtype != "select":
        raise BuildError("Full 模板的 PT 组类型变了：%s" % gtype)
    if variant == "fallback" and gtype != "fallback":
        raise BuildError("Full_Fallback 模板的 PT 组类型变了：%s" % gtype)
    return ["custom_proxy_group=" + PT_GROUP, gtype] + refs + tail


def pattern_inner(pattern, label):
    """把 (?i)(?:A|B|C) 拆成 A|B|C。"""
    if not (pattern.startswith("(?i)(?:") and pattern.endswith(")")):
        raise BuildError("%s 的正则格式变了：%r" % (label, pattern[:60]))
    return pattern[len("(?i)(?:") : -1]


def make_region_extra_groups(groups_by_name, full_groups):
    """生成 🌐 其他地区 与 🏠 家宽节点 两个 url-test 组。"""
    parts = []
    for name in REGION_GROUPS:
        if name not in groups_by_name:
            raise BuildError("模板里缺少地区组：%s" % name)
        parts.append(pattern_inner(groups_by_name[name][2], name))
    home = full_groups.get(HOME_GROUP)
    if not home:
        raise BuildError("Full 模板里没找到 %s 组" % HOME_GROUP)
    home_pat = home[2]
    parts.append(pattern_inner(home_pat, HOME_GROUP))

    others_pat = "(?i)^(?!.*(?:" + "|".join(parts) + ")).*$"
    ref = groups_by_name[REGION_GROUPS[0]]
    url, params = ref[3], ref[4]  # 与地区组相同的测速地址 / 参数

    others = ["custom_proxy_group=" + OTHERS_GROUP, "url-test", others_pat, url, params]
    home_def = ["custom_proxy_group=" + HOME_GROUP, "url-test", home_pat, url, params]
    return others, home_def


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def build(base_path: pathlib.Path, full_path: pathlib.Path, out_path: pathlib.Path, variant: str):
    lines = split_lines(read_text(base_path))
    full_lines = split_lines(read_text(full_path))
    full_groups = dict(parse_groups(full_lines))

    # 1. 规则
    lines = add_pt_ruleset(lines, full_lines)

    # 2. 策略组
    start, end = find_group_span(lines)
    groups = parse_groups(lines[start:end])
    if not groups:
        raise BuildError("没解析到策略组")

    new_groups = []
    for name, fields in groups:
        f = transform_group(name, fields, variant)
        new_groups.append((f[0].split("=", 1)[1], f))

    names = {n for n, _ in new_groups}
    names.add(PT_GROUP)  # 台湾组改名后 = 🇹🇼 台湾节点

    # 其他地区 / 家宽 的定义（只依赖地区组，先把它们算出来）
    by_name = {n: f for n, f in new_groups}
    others_def, home_def = make_region_extra_groups(by_name, full_groups)
    names.add(OTHERS_GROUP)
    names.add(HOME_GROUP)

    # 插入 PT 组：放在 🎮 Steam 后面
    pt_fields = make_pt_group(full_groups, names - {PT_GROUP}, variant)
    idx = next((i for i, (n, _) in enumerate(new_groups) if n == GROUP_AFTER_NAME), None)
    if idx is None:
        idx = next((i for i, (n, _) in enumerate(new_groups) if n == "🚀 测速工具"), len(new_groups)) - 1
    new_groups.insert(idx + 1, (PT_GROUP, pt_fields))

    # 插入 其他地区 / 家宽：放在 🎯 全球直连 前面
    idx = next((i for i, (n, _) in enumerate(new_groups) if n == GROUP_BEFORE_NAME), len(new_groups))
    new_groups[idx:idx] = [(OTHERS_GROUP, others_def), (HOME_GROUP, home_def)]

    group_lines = ["`".join(f) for _, f in new_groups]
    out_lines = lines[:start] + group_lines + lines[end:]
    text = "\n".join(out_lines)

    out_path.write_text(text, encoding="utf-8", newline="\n")
    return out_path


def verify_template(out_path: pathlib.Path, kind: str):
    """生成后的自检：引用都能找到、必需组都在、正则能编译。"""
    lines = split_lines(read_text(out_path))
    groups = {}
    for name, fields in parse_groups(lines):
        if name in groups:
            raise BuildError("%s 里有重复的策略组：%s" % (out_path.name, name))
        groups[name] = fields

    builtin = {"DIRECT", "REJECT", "PASS", "GLOBAL"}
    for name, fields in groups.items():
        for x in fields[2:]:
            if x.startswith("[]") and x[2:] not in groups and x[2:] not in builtin:
                raise BuildError("%s 里 %s 引用了不存在的组：%s" % (out_path.name, name, x[2:]))

    for l in lines:
        if l.startswith("ruleset="):
            target = l.split("=", 1)[1].split(",", 1)[0]
            if target not in groups and target not in builtin:
                raise BuildError("%s 里有规则指向不存在的组：%s" % (out_path.name, target))

    for req in (PT_GROUP, OTHERS_GROUP, HOME_GROUP, TW_NEW):
        if req not in groups:
            raise BuildError("%s 缺少策略组：%s" % (out_path.name, req))

    # 7. 流媒体组：香港必须第二位
    for name in STREAM_HK_SECOND:
        if name not in groups:
            raise BuildError("%s 缺少流媒体组：%s" % (out_path.name, name))
        refs = [x[2:] for x in groups[name][2:] if x.startswith("[]")]
        if len(refs) < 2 or refs[1] != REGION_GROUPS[0]:
            raise BuildError("%s 的 %s 第二项不是 %s：%s" % (out_path.name, name, REGION_GROUPS[0], refs[:3]))

    # 8. 漏网之鱼：全球直连必须第一位
    for name in DIRECT_FIRST_GROUPS:
        refs = [x[2:] for x in groups[name][2:] if x.startswith("[]")]
        if not refs or refs[0] != DIRECT_GROUP:
            raise BuildError("%s 的 %s 第一项不是 %s：%s" % (out_path.name, name, DIRECT_GROUP, refs[:2]))

    # 9. （仅 Fallback）故障转移：`.*` 必须在测速 URL 之前、其后不允许再有条目引用
    if kind == "fallback":
        body = groups[FAILOVER_GROUP][2:]
        if ".*" not in body:
            raise BuildError("%s 的 %s 缺少 `.*` 全量节点兑底" % (out_path.name, FAILOVER_GROUP))
        i = body.index(".*")
        if any(x.startswith("[]") for x in body[i + 1 :]):
            raise BuildError("%s 的 %s 的 `.*` 后面还有条目引用：%s" % (out_path.name, FAILOVER_GROUP, body[i + 1 :]))

    pt_refs = [x[2:] for x in groups[PT_GROUP][2:] if x.startswith("[]")]
    if not pt_refs or pt_refs[0] != DIRECT_GROUP:
        raise BuildError("%s 的 %s 第一个选项不是 %s：%s" % (out_path.name, PT_GROUP, DIRECT_GROUP, pt_refs[:2]))

    for name, fields in groups.items():
        if fields[1] == "url-test":
            pat = fields[2]
            if pat == ".*":
                continue
            try:
                re.compile(pat)
            except re.error as e:
                print("  提示：%s 的 %s 正则 Python 编译不过（%s），兴许是正常写法，请自行确认" % (out_path.name, name, e))


def main() -> int:
    outs = [
        (build(BASE_CLASH, FULL_CLASH, OUT_CLASH, "clash"), "clash"),
        (build(BASE_FALLBACK, FULL_FALLBACK, OUT_FALLBACK, "fallback"), "fallback"),
    ]
    for p, kind in outs:
        verify_template(p, kind)
        print("已生成并校验 %s" % p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as e:
        print("生成失败：%s" % e, file=sys.stderr)
        sys.exit(1)
