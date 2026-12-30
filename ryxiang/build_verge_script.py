#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从生成的 cfg/ryxiang_Clash.ini 生成 Clash Verge 全局扩展脚本。

产物：ryxiang/verge_global_script.js（数据部分自动来自 INI，勿手改）

设计：
  * INI 的 ruleset / custom_proxy_group 解析后转成 JS 常量（RX_RULE_PROVIDERS / RX_RULES / RX_PROXY_GROUPS）；
  * 住宅链式、RX_ALL_NODES 展开、url-test 组按 filter 填充、空组兜底 DIRECT、AI 两组住宅置顶
    等固定逻辑内嵌在 JS 模板里，与 ryxiang_Clash.ini 的定制语义一致；
  * cfg/ryxiang_Clash.ini 重新生成后重跑本脚本即可同步（build_templates.py 会自动调用）。

运行： python3 ryxiang/build_verge_script.py
"""

from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
INI_PATH = ROOT / "cfg" / "ryxiang_Clash.ini"
OUT_PATH = pathlib.Path(__file__).resolve().parent / "verge_global_script.js"

# 上游 rule 文件 -> (provider 名, behavior, format)
PROVIDER_FILES = {
    "Custom_Direct_Domain.mrs": ("rx_Custom_Direct_Domain", "domain", "mrs"),
    "Custom_Direct_Classical_IP.yaml": ("rx_Custom_Direct_Classical_IP", "classical", "yaml"),
    "Custom_Proxy_Domain.mrs": ("rx_Custom_Proxy_Domain", "domain", "mrs"),
    "Custom_Proxy_Classical_IP.yaml": ("rx_Custom_Proxy_Classical_IP", "classical", "yaml"),
    "Steam_CDN_Domain.mrs": ("rx_Steam_CDN_Domain", "domain", "mrs"),
    "Steam_CDN_Classical_IP.yaml": ("rx_Steam_CDN_Classical_IP", "classical", "yaml"),
    "Custom_Port_Direct.yaml": ("rx_Custom_Port_Direct", "classical", "yaml"),
}


class GenError(Exception):
    pass


def _load_ruleset_lines():
    lines = []
    for raw in INI_PATH.read_text(encoding="utf-8").split("\n"):
        line = raw.strip()
        if line.startswith("ruleset=") and not line.startswith(";"):
            lines.append(line[len("ruleset="):])
    if not lines:
        raise GenError("%s 里没有 ruleset" % INI_PATH)
    return lines


def _load_group_lines():
    lines = []
    for raw in INI_PATH.read_text(encoding="utf-8").split("\n"):
        line = raw.strip()
        if line.startswith("custom_proxy_group=") and not line.startswith(";"):
            lines.append(line[len("custom_proxy_group="):])
    if not lines:
        raise GenError("%s 里没有 custom_proxy_group" % INI_PATH)
    return lines


def build_providers_and_rules():
    providers = {}
    rules = []
    for entry in _load_ruleset_lines():
        target, body = entry.split(",", 1)
        parts = body.split(",")
        if parts[0].startswith("[]"):
            kind = parts[0][2:]
            if kind == "MATCH" or kind == "FINAL":
                rules.append("MATCH,%s" % target)
            elif kind in ("GEOSITE", "GEOIP"):
                rule = ",".join([kind, *parts[1:], target])
                if kind == "GEOIP" and "no-resolve" not in rule:
                    rule += ",no-resolve"
                rules.append(rule)
            else:
                raise GenError("未知内联规则类型：%s" % kind)
        elif parts[0].startswith(("clash-domain:", "clash-classic:")):
            url = parts[0].split(":", 1)[1]
            interval = int(parts[1]) if len(parts) > 1 and parts[1] else 28800
            basename = url.rsplit("/", 1)[-1]
            if basename not in PROVIDER_FILES:
                raise GenError("未知 rule 文件 %s，请在 PROVIDER_FILES 补充映射" % basename)
            pname, behavior, fmt = PROVIDER_FILES[basename]
            providers[pname] = {
                "type": "http", "format": fmt, "behavior": behavior,
                "url": url, "path": "./%s" % pname, "interval": interval,
                "proxy": "DIRECT",
            }
            rules.append("RULE-SET,%s,%s" % (pname, target))
        else:
            raise GenError("无法解析 ruleset：%s" % entry)
    return providers, rules


def build_groups():
    groups = []
    for entry in _load_group_lines():
        f = entry.split("`")
        if len(f) < 3:
            continue
        name, typ = f[0], f[1]
        rest = f[2:]
        if typ == "select":
            proxies, url = [], None
            for m in rest:
                if m.startswith("[]"):
                    proxies.append(m[2:])
                elif m == ".*":
                    # 转换器语法：运行时展开为全部订阅节点（排除住宅）
                    proxies.append("RX_ALL_NODES")
                elif m.startswith("http"):
                    url = m
                else:
                    raise GenError("select 组 %s 有无法识别的成员：%s" % (name, m))
            g = {"name": name, "type": "select", "proxies": proxies}
            if url:
                g["url"] = url
        elif typ in ("url-test", "fallback"):
            if len(rest) < 3:
                raise GenError("%s 组字段不足：%s" % (name, entry))
            g = {"name": name, "type": typ, "filter": rest[0], "url": rest[-2]}
            timing = rest[-1].split(",")
            g["interval"] = int(timing[0]) if timing[0] else 300
            if typ == "url-test" and timing[-1]:
                g["tolerance"] = int(timing[-1])
        else:
            raise GenError("未知组类型：%s（%s）" % (typ, name))
        groups.append(g)
    return groups


JS_TEMPLATE = """// Clash Verge 全局扩展脚本（自动生成，勿手改）
// 生成器：ryxiang/build_verge_script.py；数据来源：cfg/ryxiang_Clash.ini
// INI（模板定制）变更后由自动同步工作流重新生成；本文件改动请在生成器/模板层面进行。
//
// 行为与 OpenClash 端对齐：
//   * 规则 / 策略组 / rule-providers 与 cfg/ryxiang_Clash.ini 一致；
//   * 住宅链式：独立组「🏠 静态住宅 IP」+ 🤖 ChatGPT / 🤖 AI服务 置顶，不进 家宽/手动/自动选择；
//   * select 组的 RX_ALL_NODES 占位运行时展开为全部订阅节点（等价于模板里的 `.*`）；
//   * url-test 组按 filter 正则填充成员；某地区无节点时兜底 DIRECT，保证配置可载入。

const RX_RULE_PROVIDERS = __RULE_PROVIDERS__;

const RX_RULES = __RULES__;

const RX_PROXY_GROUPS = __PROXY_GROUPS__;

function main(config, profileName) {
  config.proxies = config.proxies || [];
  config["proxy-groups"] = config["proxy-groups"] || [];
  // GEOIP / GEOSITE 走本机 geoip.dat / geosite.dat
  config["geodata-mode"] = true;

  // ===== 1. 整体覆盖：对齐 cfg/ryxiang_Clash.ini =====
  config["rule-providers"] = RX_RULE_PROVIDERS;
  config.rules = RX_RULES.slice();
  // 拷贝一份，避免重复执行时污染常量
  config["proxy-groups"] = RX_PROXY_GROUPS.map(function (g) {
    const c = Object.assign({}, g);
    if (c.proxies) c.proxies = c.proxies.slice();
    return c;
  });

  // ===== 2. 住宅 IP 链式 =====
  const RESI = {
    name: "🏠 静态住宅 IP - 链式",
    type: "socks5",
    server: "198.154.89.151",
    port: 6242,
    username: "xcwloczd",
    password: "luu2n2g34uk8",
    udp: true,
    "dialer-proxy": "🔗 前置节点 (自动选择)",
  };
  const CHAIN_NAME = RESI["dialer-proxy"];
  const RESI_GROUP = "🏠 静态住宅 IP";
  const AI_GROUPS = ["🤖 ChatGPT", "🤖 AI服务"];

  // 前置自动优选组：全部订阅节点（排除住宅节点本身避免回环）
  const names = config.proxies
    .filter(p => p && p.name && p.name !== RESI.name)
    .map(p => p.name);

  if (names.length > 0) {
    let chain = config["proxy-groups"].find(g => g.name === CHAIN_NAME);
    if (!chain) {
      chain = { name: CHAIN_NAME, type: "url-test", url: "https://www.gstatic.com/generate_204", interval: 300, tolerance: 50 };
      config["proxy-groups"].push(chain);
    }

    // 写入 / 更新住宅节点
    const idx = config.proxies.findIndex(p => p && p.name === RESI.name);
    if (idx > -1) config.proxies[idx] = RESI;
    else config.proxies.push(RESI);

    // 前置链式组只放订阅节点（排除住宅，避免回环）
    chain.proxies = names;

    // select 组的 RX_ALL_NODES 占位 → 全部订阅节点（排除住宅）
    for (const g of config["proxy-groups"]) {
      if (g.type === "select" && g.proxies && g.proxies.includes("RX_ALL_NODES")) {
        const rest = g.proxies.filter(n => n !== "RX_ALL_NODES");
        g.proxies = rest.concat(names);
      }
    }

    // 住宅独立组 + AI 两组置顶（不进 家宽/手动/自动选择）
    if (!config["proxy-groups"].some(g => g.name === RESI_GROUP)) {
      config["proxy-groups"].push({ name: RESI_GROUP, type: "select", proxies: [RESI.name] });
    }
    for (const g of config["proxy-groups"]) {
      if (AI_GROUPS.includes(g.name)) {
        g.proxies = (g.proxies || []).filter(n => n !== RESI.name && n !== RESI_GROUP);
        g.proxies.unshift(RESI.name);
      }
    }
  }

  // ===== 3. 按 filter 正则填充 url-test 组成员 =====
  // 排除住宅节点；某地区无节点时兜底 DIRECT（内核禁止空成员组）
  const allNames = config.proxies
    .filter(p => p && p.name && p.name !== RESI.name)
    .map(p => p.name);

  // 后行断言兼容处理（供不支持 (?<!...) 的脚本引擎使用）；(?i) 转为 "i" 标志
  function stripLookbehind(p) {
    let out = "", i = 0;
    while (i < p.length) {
      if (p.substr(i, 4) === "(?<!") {
        let depth = 1;
        i += 4;
        while (i < p.length && depth > 0) {
          if (p[i] === "(") depth++;
          else if (p[i] === ")") depth--;
          i++;
        }
      } else {
        out += p[i];
        i++;
      }
    }
    return out;
  }

  for (const g of config["proxy-groups"]) {
    if (g.type !== "url-test" && g.type !== "fallback") continue;
    if (g.name === CHAIN_NAME) continue;
    let matched = [];
    if (g.filter) {
      try {
        const pat = stripLookbehind(String(g.filter).replace(/^\\(\\?i\\)/, ""));
        const re = new RegExp(pat, "i");
        matched = allNames.filter(n => re.test(n));
      } catch (e) {
        matched = [];
      }
    }
    g.proxies = matched.length ? matched : ["DIRECT"];
    delete g.filter;
  }

  return config;
}
"""


def main():
    if not INI_PATH.exists():
        raise GenError("找不到 %s，请先运行 build_templates.py" % INI_PATH)
    providers, rules = build_providers_and_rules()
    groups = build_groups()

    js = (
        JS_TEMPLATE
        .replace("__RULE_PROVIDERS__", json.dumps(providers, ensure_ascii=False, indent=2))
        .replace("__RULES__", json.dumps(rules, ensure_ascii=False, indent=2))
        .replace("__PROXY_GROUPS__", json.dumps(groups, ensure_ascii=False, indent=1))
    )
    OUT_PATH.write_text(js, encoding="utf-8", newline="\n")
    print("已生成 %s（rules %d 条 / 组 %d / providers %d）" % (OUT_PATH.relative_to(ROOT), len(rules), len(groups), len(providers)))


if __name__ == "__main__":
    try:
        main()
    except GenError as e:
        raise SystemExit("生成失败：%s" % e)
