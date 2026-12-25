# versionback


[![ci](https://github.com/xuange-hu/versionback/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/xuange-hu/versionback/actions/workflows/ci.yml) [![v1](https://img.shields.io/badge/tag-v1-blue)](https://github.com/xuange-hu/versionback/releases/tag/v1)

**「更新」把版本从 2.4 退回 1.9，旧漏洞重新开门。versionback 用语义版本比较找出披着「更新」外衣的倒退。** 零依赖 Python 3.10+；text/json 双出口共用同一份 Report；每条结论带可复核证据。

## 三步跑通

```bash
cd versionback
python -m pip install "versionback @ git+https://github.com/xuange-hu/versionback@v1"
python -m versionback --before config/before.json --after config/after.json
python -m versionback --before config/before.json --after config/after.json --format json
python -m versionback --before config/before.json --after config/after.json --fail-on critical
```

第一条命令输出：

```text
versionback report
  scanned   : 1
  findings  : 2
  [critical] VB001 after.json:2 version regressed on update
             evidence: 2.4.0 -> 1.9.0
  [high    ] VB003 after.json:2 version went backwards then forwards
             evidence: history=['1.0.0', '1.9.0', '2.4.0', '1.9.0']
```

## 规则表

| ID | 严重度 | 判据 |
|---|---|---|
| VB001 | critical | after version is lower than before version |
| VB002 | critical | version matches an explicitly deprecated range |
| VB003 | high | non-monotonic version history detected |
| VB004 | medium | version string cannot be parsed as semver |

## 设计要点

- Versions are parsed as numeric semver triples; non-parseable strings become VB004, never a silent skip.
- Regression uses lexicographic tuple comparison on (major, minor, patch).
- A deprecated range can be supplied by the before release; restored versions inside it are critical.
- Non-monotonic history (a decrease anywhere) is a separate high signal.

## 输出契约

- 零命中必须写 note，明确「未命中 ≠ 安全」。
- 解析失败写 errors，不静默跳过。
- text/json 只消费同一个 Report，格式化阶段禁止二次筛选。
- `--fail-on` 控制 findings 退出码；`none` 对 findings 恒为 0；解析或 I/O 错误固定退出 2。

## 热点交叉

2026-12 供应链 downgrade attack（errata/回滚投毒）+ Docker Sandboxes 恶意 kit 更新。与 updateproof(v8) 的签名对账不同：这里只做版本号的单调性判断（双文件对账）。

## 许可

MIT — xuange-hu
