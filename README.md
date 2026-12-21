# OmegaProxyOptions

ZeroOmega（SwitchyOmega 的分支）浏览器代理插件的配置与自动分流规则仓库。用于集中管理情景模式备份与 Auto 自动分流规则，方便在多设备间恢复和同步浏览器代理配置。

## 目录结构

```text
.
├── LICENSE                                             # Apache License 2.0
├── README.md
└── 20261221/
    ├── OmegaRules_Auto.sorl                            # Auto 自动分流的条件规则列表
    └── ZeroOmegaOptions-2026-12-21T09_05_34.774Z.bak  # ZeroOmega 完整选项备份
```

## 文件说明

### `OmegaRules_Auto.sorl`

ZeroOmega 规则列表文件（SwitchyOmega Conditions 格式），供 Auto 自动分流情景模式订阅使用。

- 要求：ZeroOmega >= 2.3.2
- 日期：2026-12-21
- 内容：域名 / IP 条件规则，其中 `*.` 匹配子域名，`!` 前缀表示排除（取反）条件
- 用法参考：https://github.com/FelisCatus/SwitchyOmega/wiki/RuleListUsage

### `ZeroOmegaOptions-*.bak`

ZeroOmega 插件选项的完整 JSON 备份，包含全部情景模式与全局设置。

| 情景模式 | 类型 | 说明 |
| --- | --- | --- |
| `Auto` | SwitchProfile | 自动分流：默认直连（`direct`），命中规则走 `ClashVerge` |
| `ClashVerge` | FixedProfile | 固定代理 |
| `v2rayN` | FixedProfile | 固定代理 |
| `Hiddify` | FixedProfile | 固定代理 |

Auto 模式订阅的规则列表为 AutoProxy 格式，上游规则源为 gfwlist：

```text
https://gcore.jsdelivr.net/gh/gfwlist/gfwlist/gfwlist.txt
```

## 下载安装

### ZeroOmega（推荐，本仓库配置要求 >= 2.3.2）

- [GitHub](https://github.com/zero-peak/ZeroOmega/releases) — 离线安装包（`.crx` / `.zip`）
- [Chrome](https://chromewebstore.google.com/detail/proxy-switchyomega-3-zero/pfnededegaaopdmhkdmcofjmoldfiped) — Chrome 网上应用店

### SwitchyOmega（原版）

- [GitHub](https://github.com/FelisCatus/SwitchyOmega/releases) — 离线安装包（`.crx` / `.zip`）
- [Chrome](https://chrome.google.com/webstore/detail/proxy-switchyomega/padekgcemlokbadohgkifijomclgjgif) — Chrome 网上应用店

> 无法访问 Chrome 商店时，可从 GitHub 下载安装包，在浏览器扩展页开启「开发者模式」后加载已解压的扩展程序。

## 使用方法

### 恢复选项备份

1. 安装 ZeroOmega（或 SwitchyOmega）浏览器扩展，详见[下载安装](#下载安装)。
2. 打开插件选项页，进入「备份 / 恢复」（或「导入 / 导出」）。
3. 选择 `20261221/ZeroOmegaOptions-2026-12-21T09_05_34.774Z.bak` 导入。
4. **重要**：按本机代理客户端的实际协议、地址和端口，修改 `ClashVerge`、`v2rayN`、`Hiddify` 三个固定代理模式的参数。

### 订阅自动分流规则

1. 在选项页中打开 `Auto` 情景模式，进入「规则列表」设置并启用规则列表。
2. 填入本仓库中 `OmegaRules_Auto.sorl` 的 raw 地址，或新建规则列表并粘贴文件内容。
3. 保存后按需设置自动更新间隔，然后手动更新一次确认规则生效。

## 注意事项

- 备份文件中的代理地址与端口为导出时的本机环境，导入其他设备后需按实际情况修改。
- 自动分流规则依赖第三方规则源（gfwlist），其可用性由上游维护者决定，请自行评估与定期更新。
- 本项目仅用于浏览器代理配置的管理与同步，使用时应遵守所在地区的法律法规。

## 许可证

本项目基于 [Apache License 2.0](LICENSE) 开源。
