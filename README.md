# Cinematic Director Suite

Cinematic Director Suite 是一套给 Codex 使用的电影导演工作流 Plugin。它把一个镜头请求按需路由到构图、可见人物表演、台词声音表演和即梦 / Seedance 执行适配，同时通过共享 Director Package 保持导演意图、锁定字段和专业边界。

当前版本：`v1.0.0-beta.1`（Beta）

## 包含的 Skills

- `cinematic-director`：跨两个以上专业层时的总导演、路由与质量控制。
- `cinematic-composition-director`：机位、景别、焦段感、构图、空间调度、物理光影、连续性与视觉节奏。
- `emotion-to-performance`：把人物状态转换成克制、可见、连续的表演。
- `dialogue-emotion-director`：设计台词、旁白和画外音的可听声音表演。
- `jimeng-seedance-director`：把已批准的导演方案转换成即梦 / Seedance 中文执行提示词。

## 安装

需要已登录的 Codex CLI，并确保 Git 可用。把下面的 `OWNER/REPOSITORY` 换成朋友发给你的 GitHub 仓库地址。

安装固定 Beta 版本：

```powershell
codex plugin marketplace add OWNER/REPOSITORY@v1.0.0-beta.1
codex plugin add cinematic-director-suite@cinematic-director-suite
```

安装后启动一个新的 Codex 任务，让新安装的 Skills 进入 discovery。

如果你拿到的是本地仓库副本，可在仓库根目录运行：

```powershell
codex plugin marketplace add .
codex plugin add cinematic-director-suite@cinematic-director-suite
```

检查安装：

```powershell
codex plugin marketplace list
codex plugin list --marketplace cinematic-director-suite --available --json
```

## 使用

直接描述你要的镜头即可，Plugin 会按需选择最少的专业层。例如：

```text
设计一个 8 秒镜头：女孩第一次看见山一样巨大的动物，先停住呼吸再慢慢抬头，最后转成 Seedance 提示词。
```

也可以显式调用某个 Skill：

```text
$cinematic-director-suite:cinematic-composition-director 只调整机位和前中后景，其他全部锁定。
```

## 启用与禁用

在 Codex CLI 中启动 `codex`，输入 `/plugins`，找到已安装的 `cinematic-director-suite`，按 `Space` 切换启用或禁用。切换后启动新任务。

在 ChatGPT 桌面应用中，也可以在 Plugins 页面打开该 Plugin 的详情并切换状态。

## 升级

如果 marketplace 跟踪仓库分支：

```powershell
codex plugin marketplace upgrade cinematic-director-suite
codex plugin add cinematic-director-suite@cinematic-director-suite
```

如果安装时固定在版本 tag，请先移除旧安装和旧 marketplace，再把下方 `NEW_TAG` 换成目标版本：

```powershell
codex plugin remove cinematic-director-suite@cinematic-director-suite
codex plugin marketplace remove cinematic-director-suite
codex plugin marketplace add OWNER/REPOSITORY@NEW_TAG
codex plugin add cinematic-director-suite@cinematic-director-suite
```

升级后启动新任务。

## 卸载

```powershell
codex plugin remove cinematic-director-suite@cinematic-director-suite
codex plugin marketplace remove cinematic-director-suite
```

也可以在 `/plugins` 浏览器或 ChatGPT 桌面应用的 Plugins 页面选择卸载。卸载后启动新任务。

## Beta 边界

- 该版本已通过 24 项自然语言 Live Smoke、5 项显式 Plugin Smoke、41 项 Suite Tests 和 12 项 Composition v2 Tests。
- Live 路由依赖模型判断；测试集全绿不等于所有表达都能确定性命中。
- 即梦 / Seedance 目前验证到提示词与合同层，没有包含生成视频的视觉验收。
- Plugin 不会替你改写已锁定的导演艺术核心；平台无法实现时应返回冲突或限制，而不是静默替换方案。

发布说明见 [RELEASE_NOTES.md](RELEASE_NOTES.md)。
