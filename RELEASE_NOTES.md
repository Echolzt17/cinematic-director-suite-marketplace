# Release Notes

## v1.0.0-beta.1 — 2026-08-11

状态：**BETA**

这是 Cinematic Director Suite 第一个面向朋友安装测试的 Beta Release。本次只做 Release Hardening，没有扩展功能，也没有修改导演核心。

### 发布内容

- GitHub-ready repo marketplace：`.agents/plugins/marketplace.json`
- 单一权威 Plugin：`plugins/cinematic-director-suite/`
- Plugin manifest 版本：`1.0.0-beta.1`
- 面向测试者的安装、升级、卸载、启用和禁用流程
- Live smoke runner 对当前 Codex CLI provider 覆盖行为的兼容修正

### Legacy cleanup

- 四个旧版独立 Skill 已逐文件比较。
- 所有电影导演职责范围内的通用能力均由 Plugin v2 保留或增强。
- 旧版专属的账号模仿与产品 / 宣传片触发不属于当前导演核心；其可迁移机制已进入环境叙事、景别呼吸和自然光规则。
- 清理前已做 SHA-256 校验备份；旧版被移出 Skill discovery，没有永久删除唯一数据。

### 验证结果

- Live Natural Language Smoke Tests：24/24 route、24/24 status、24/24 process PASS
- Explicit Plugin Smoke Tests：5/5 route、5/5 status、5/5 process PASS
- Suite Tests：41/41 PASS
- Composition v2 Tests：12/12 PASS

### 已知风险

- 模型路由具有概率性，模型、描述或宿主版本变化后应重跑 live smoke。
- 即梦 / Seedance 只验证到提示词与合同层，尚未做生成视频视觉验收。
- 当前仓库未声明开源许可证；公开发布前需要由仓库所有者选择许可证。
