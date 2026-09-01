# 红色教育数字平台 — 部署记录

> 按用户要求，逐步记录部署到阿里云 ECS（华东1·杭州，公网 `47.98.62.190`，Windows Server 2022 数据中心版 64 位）的全过程。遇任何异常或问题立即补录，任务结束后交付本文件。

## 一、凭证与安全保障

- 服务器登录账号：`administrator`
- 登录密码：`********`（已脱敏，本文件不记录明文；仅在本会话内部用于部署操作）
- 安全约定：密码不以明文出现在本记录或任何外发文件中；任务结束后建议用户修改一次密码。

## 二、部署前提（需在阿里云控制台完成）

- [ ] 将公网 IP 转为弹性公网 IP（EIP）并绑回实例（保二维码永久有效）
- [ ] 安全组入方向开放：`80`、`443`、`3389`
- [ ] 开放用于远程部署的管理端口：`22`（SSH）或 `5985`（WinRM）
- [ ] 确认实例当前可远程登录

## 三、步骤记录

### 步骤 0 — 任务开始 / 连接可行性测试

- 时间：2026-08-06 23:39
- 目的：确认从当前环境能否到达服务器，以及哪个登录端口（RDP/SSH/WinRM）可用。
- 原因：本环境无法驱动图形桌面（RDP），只能用命令行（SSH 或 WinRM）远程部署，因此必须先验证可达的管理端口。
- 动作：对 `47.98.62.190` 测试端口 `3389 / 22 / 5985 / 80 / 443` 连通性，并检测本机是否有 `ssh` 客户端。
- 测试结果（修正 `$host` 保留变量 bug 后重测）：
  - `47.98.62.190:3389` = **False**
  - `47.98.62.190:22` = **False**
  - `47.98.62.190:5985`(WinRM) = **False**
  - `47.98.62.190:80` = **False**
  - `47.98.62.190:443` = **False**
  - 本机 `ssh` 客户端：available
- 通用出网探测（验证是否本环境断网）：
  - `8.8.8.8:53` = **True**
  - `223.5.5.5:53` = **True**
  - `https://www.aliyun.com` = **200**
- 结论（异常）：本环境**具备公网出网能力**，但**无法访问目标服务器任何端口**。结合用户平时可正常登录，判断为**阿里云安全组/Windows 防火墙仅放行用户本人 IP**，将本助手环境的出口 IP 拒绝。此外本环境无法驱动图形桌面（RDP），故"助手直接远程登录部署"在当前条件下不可行。

### 步骤 1 — 异常上报与方案调整（与用户商定）

- 异常：助手环境出口 IP 被服务器安全组拦截，无法远程 SSH/WinRM/RDP 部署。
- 调整方案：**改为"一键部署包"方式**——助手在本地准备好完整的部署包（项目代码 + Node 安装包 + NSSM + 自动化部署脚本 `deploy.ps1`），用户通过自己已有的远程桌面（RDP）登录服务器，把包复制进去、以管理员运行 `deploy.ps1` 即可完成部署。
- 优点：不依赖助手能连服务器；用户在自己管理员会话里执行，无需把密码交给任何脚本；步骤仍全部记录于此文档。
- 凭证处理：此方案下**不需要使用用户提供的管理员密码**（脚本在用户已登录的管理员会话中运行），密码保持私密，仅用户本人知晓。
- 备选（未采用）：让用户把助手出口 IP 加入安全组放行 22/5985 后由助手远程部署；但因出口 IP 动态且 RDP 不可驱动，可靠性低，故优先采用一键包方案。

### 步骤 2 — 制作一键部署包（在助手本地完成）

- 暂存目录：`D:\MiMo\Code\WorkWeb\red-platform-deploy\`
- 复制项目文件（排除 `node_modules`/`.git`/`data`，保留 `downloads/` 占位文件：cpp-longmarch-win.zip、longmarch-question-bank.docx、cpp-classroom-guide.pdf）。
- 内置运行环境：
  - `node-v20.18.0-x64.msi`（25.39 MB，LTS）
  - `nssm.exe`（0.32 MB，用于注册 Windows 服务）
  - `node_modules`（9.8 MB，已安装，支持离线部署，脚本仅在缺失时联网 `npm install`）
- 编写 `deploy.ps1`：自动提权 → 装 Node → 装依赖 → NSSM 注册服务 `RedPlatform`（环境变量 `PORT=80`、`BASE_URL=http://47.98.62.190`）→ 放行防火墙 80 → 健康检查。
- 压缩为交付物：`D:\MiMo\Code\WorkWeb\red-platform-deploy.zip`（26.61 MB）。

### 步骤 3 — 交付与用户执行步骤（待用户操作）

- 交付物：`red-platform-deploy.zip` + 本记录文档 `deploy-log.md`。
- 控制台前置（用户在阿里云完成）：
  1. 将公网 IP 转为\*\*弹性公网 IP（EIP）\*\*并绑回实例（保二维码永久有效；转换免费，绑实例后免配置费）。
  2. **安全组入方向开放 `80`**（及 `443`/`3389`），否则外部访问不到。
- 服务器上执行：
  1. 通过\*\*远程桌面（RDP）\*\*登录服务器（用户本人管理员会话）。
  2. 把 `red-platform-deploy.zip` 复制进去，解压到 `C:\red-platform-deploy`。
  3. 右键 `deploy.ps1` → **使用 PowerShell 运行（管理员）**，等待脚本完成。
  4. 浏览器访问 `http://47.98.62.190` 验证四大模块。
- 安全说明：本方式**不需要提供管理员密码**（脚本在用户已登录的管理员会话中运行），密码保持私密。
- 已知遗留（上线前需补）：`admin.html` 审核后台仍无登录保护；视频建议走 OSS/外链以省流量与磁盘。

### 步骤 4 — 用户侧：阿里云安全组与 EIP 配置详细步骤（2026-08-08 补充）

> 本步骤在阿里云 Web 控制台完成，助手无法代为操作（无 AK/SK、连不到服务器）。属"用户执行"范畴，此处给出可执行步骤与表单填写样本。

**前提确认**：用户当前能用 RDP（3389）登录，说明安全组对 3389 已放行（授权对象为用户名下 IP 或 0.0.0.0/0）。本次重点新增 **80**（网站）与可选 **443**（HTTPS）。

**安全组入方向开放 80 的操作路径（控制台）**：

1. 浏览器打开 <https://ecs.console.aliyun.com> → 登录阿里云账号。
2. 左侧"实例与镜像 → 实例"，找到华东1（杭州）的目标实例，点击实例 ID 进入详情。
3. 详情页点击"安全组"页签 → 看到关联的安全组（如 `sg-bp1...`）。
4. 点击该**安全组 ID** 超链接 → 进入安全组规则页 → 切到"**入方向**"。
5. 点击"**手动添加**"，按下方表格填一条规则：

| 字段         | 网站端口 80                 | HTTPS 443（可选） |
| ---------- | ----------------------- | ------------- |
| 授权策略       | 允许                      | 允许            |
| 协议类型       | 自定义 TCP                 | 自定义 TCP       |
| 端口范围       | 80/80                   | 443/443       |
| 授权对象（CIDR） | **0.0.0.0/0**（所有人可访问网站） | 0.0.0.0/0     |
| 优先级        | 1（默认）                   | 1             |
| 描述         | 红色教育平台-Web              | 红色教育平台-HTTPS  |

1. 点"确定"保存；要 443 再重复添加一条。
2. 验证：规则出现后，外部即可经 `http://47.98.62.190` 访问。

**重要安全提示**：

- 80/443 的"授权对象"必须是 `0.0.0.0/0`，否则合作小学师生访问不到。
- **3389（RDP）不要设成 0.0.0.0/0 全开放**；建议改为本人办公网络固定公网 IP（查本机 IP 后填 `x.x.x.x/32`），降低被暴力破解风险。
- 安全组与 Windows 防火墙是两层：安全组放行后，服务器本地防火墙由 `deploy.ps1` 自动放行 80，无需手动。

**EIP 转换（与 80 同一控制台，建议先做）**：

- 实例列表勾选实例 → "更多 → 网络和安全组 → 转换为弹性公网 IP"，按提示确认（转换免费，绑实例后免配置费，IP 不变）。

### 步骤 5 — 问题排查：部署包无法复制到服务器（2026-08-08）

> 用户反馈：远程桌面登录后，无法把本机 `D:\MiMo\Code\WorkWeb\red-platform-deploy.zip` 复制到服务器。

**先判断连接方式（两种常见情形）**：

- 情形 A：用本机"远程桌面连接"客户端（mstsc）登录。
- 情形 B：用阿里云控制台 → 实例 → "远程连接" → Workbench（网页版终端）。

**情形 A 解法（mstsc 驱动器映射，最推荐）**：

1. 断开当前连接，重新打开"远程桌面连接"（mstsc）。
2. 点"显示选项" → "本地资源" 选项卡 → 点"详细信息"。
3. 展开"驱动器"，勾选你放压缩包的盘（如 D 盘），确定。
4. 连接后，服务器"此电脑"会出现形如"D 盘 在 <你的电脑名> 上"的磁盘，直接把 zip 复制到 `C:\` 并解压。

- 备注：只想复制单个文件也可确认"本地资源"里"剪贴板"已勾选，本机复制→服务器粘贴。

**情形 B 解法（控制台 Web 连接 / Workbench）**：

- 进入 ECS 控制台 → 实例 → "远程连接" → 选 **Workbench**（不要选 VNC，VNC 没有文件助手）→ 登录。
- 登录后，在终端窗口的**左侧竖向工具栏**找一个**文件夹/文件管理图标**（常标注"文件"或"文件助手"），点击展开文件管理面板。
- 面板上方有"**上传文件**"按钮，点它选择本机 `red-platform-deploy.zip` 上传；记下目标路径（默认如 `C:\Users\Administrator`）。
- 上传完成后，在 Workbench 终端里把文件移动到 `C:\red-platform-deploy` 并解压。
- 注意：纯文本可复制粘贴，文件只能走文件助手；若左侧栏没该图标，多半是用了 VNC 登录，改选 Workbench 即可。

**兜底方案（以上都不行）**：

1. 网盘中转：本机传百度网盘/微信文件传输助手，服务器登录同账号下载。
2. OSS 中转：上传到阿里云 OSS，服务器浏览器下载（需 AK）。
3. 临时 HTTP：本机与服务器同内网/VPN 时，本机 `python -m http.server 8000`，服务器访问 `http://<本机内网IP>:8000` 下载。

### 步骤 6 — 问题排查：右键 deploy.ps1 闪退（2026-08-08）

> 用户反馈：在服务器上右键 `deploy.ps1` → "使用 PowerShell 运行（管理员）"，PowerShell 窗口一闪而过，无任何输出。

**根因（已定位）**：

- "使用 PowerShell 运行" 右键项以**普通权限**启动，且运行结束会**自动关闭窗口**。
- 脚本原第 17-21 行有"自动提权"逻辑：检测到非管理员就 `Start-Process -Verb RunAs` 重新拉起自己并 `exit`。
- 在 Workbench/远程会话中 UAC 不弹窗，`RunAs` 新进程静默失败，原窗口 `exit` 关闭 → 表现为"闪退"，部署实际未执行。
- 结论：此前的闪退**不是成功**，而是脚本根本没跑起来。

**修复（两件事）**：

1. 已重写 `deploy.ps1`：去掉不可靠的自动提权；非管理员时给出红色提示并 `Read-Host` 暂停（不再静默退出）；开头放宽执行策略；末尾加暂停便于查看结果。已重新打包 `red-platform-deploy.zip`。
2. 正确运行方式（关键）：
   - 服务器上按 Win 键搜 **PowerShell** → 右键 **以管理员身份运行**（UAC 确认）。
   - 在打开的窗口输入：
     ```
     cd C:\red-platform-deploy
     powershell -ExecutionPolicy Bypass -File .\deploy.ps1
     ```
   - 窗口保持打开，可看到每一步输出/报错。

**验证部署是否成功**：

- 浏览器访问 `http://47.98.62.190`。
- 或 PowerShell 执行：`Get-Service RedPlatform`；`netstat -an | findstr :80`。
- 日志：`C:\red-platform\logs\service.log`。

### 步骤 7 — 问题排查：deploy.ps1 在 nssm 检查处报 `$nssm` 空值（2026-08-09）

> 用户反馈：按步骤 6 的正确方式（管理员 PowerShell → `powershell -ExecutionPolicy Bypass -File .\deploy.ps1`）运行后，脚本在 nssm 注册环节中断，报错：

```
Test-Path : 无法将参数绑定到参数"Path"，因为该参数是空值。
所在位置 C:\red-platform-deploy\deploy.ps1:59 字符: 21
+ if (-not (Test-Path $nssm)) {
```

**根因（已定位）**：

- 报错位置 `deploy.ps1:59` 与当前仓库版本（nssm 检查在 63 行）不一致 → 说明**服务器上跑的仍是旧版 deploy.ps1**，用户未重新上传修复后的新 zip，仍在执行旧脚本。
- 旧版脚本中 `$nssm` 变量在逻辑上可能未被赋值（空值 null），传入 `Test-Path` 触发"参数空值"校验错误；脚本在**步骤 1（复制项目）和步骤 2（安装 Node）已成功执行**（日志可见 `Node 版本: v20.18.0`），仅步骤 4（注册服务）未完成。
- 附带现象：服务器 PowerShell 控制台中文显示为乱码（GBK/UTF-8 编码错配），属显示问题不影响逻辑；已在新脚本中改为纯英文输出规避。

**修复（两件事）**：

1. 已重写 `deploy.ps1`：nssm 路径改用 `Join-Path $InstallDir "nssm.exe"` 字面量赋值（永不空值）；并在缺失时先尝试从部署包复制、再联网下载、最后显式报错退出；脚本全英文避免乱码。已重新打包 `red-platform-deploy.zip`（26.61 MB，含 nssm.exe 与 node_modules）。
2. 因步骤 1/2 已完成，无需重跑整个脚本。给出**续命命令**（见下"用户立即执行"），在已打开的管理员 PowerShell 中直接粘贴即可完成注册服务 + 防火墙 + 健康检查。

**用户立即执行（续命命令，粘贴到管理员 PowerShell）**：

```powershell
$ErrorActionPreference = "Stop"
$InstallDir = "C:\red-platform"
$PORT = 80
$BASE_URL = "http://47.98.62.190"
$SvcName = "RedPlatform"
$nssm = Join-Path $InstallDir "nssm.exe"
if (-not (Test-Path $nssm)) {
    Write-Host "nssm not found, downloading..."
    $z = Join-Path $env:TEMP "nssm.zip"
    Invoke-WebRequest -Uri "https://nssm.cc/release/nssm-2.24.zip" -OutFile $z -TimeoutSec 120
    Expand-Archive -Path $z -DestinationPath (Join-Path $env:TEMP "nssm-tmp") -Force
    Copy-Item (Join-Path $env:TEMP "nssm-tmp\nssm-2.24\win64\nssm.exe") $nssm -Force
    Remove-Item $z, (Join-Path $env:TEMP "nssm-tmp") -Recurse -Force
}
& $nssm stop $SvcName 2>$null
& $nssm remove $SvcName confirm 2>$null
& $nssm install $SvcName (Join-Path $env:ProgramFiles "nodejs\node.exe")
& $nssm set $SvcName AppParameters "$InstallDir\server.js"
& $nssm set $SvcName AppDirectory $InstallDir
& $nssm set $SvcName AppEnvironmentExtra "PORT=$PORT" "BASE_URL=$BASE_URL"
& $nssm set $SvcName AppStdout "$InstallDir\logs\service.log"
& $nssm set $SvcName AppStderr "$InstallDir\logs\service.log"
& $nssm set $SvcName DisplayName "RedPlatform"
& $nssm set $SvcName Description "Red education platform"
& $nssm start $SvcName
New-NetFirewallRule -DisplayName "RedPlatform-$PORT" -Direction Inbound -Protocol TCP -LocalPort $PORT -Action Allow -ErrorAction SilentlyContinue
Start-Sleep 4
try { $h = Invoke-WebRequest -Uri "http://localhost:$PORT/api/health" -UseBasicParsing -TimeoutSec 10; Write-Host ("Health check OK: " + $h.StatusCode + " " + $h.Content) } catch { Write-Host ("Health check FAILED, see " + $InstallDir + "\logs\service.log") }
```

**预期结果**：脚本输出 `Service started`、防火墙规则创建、健康检查返回 `200` 与 `{"status":"ok"}` 之类内容。随后浏览器访问 `http://47.98.62.190` 应见平台首页。

**后续建议**：若希望保持与部署包一致，可重新上传修复后的 `red-platform-deploy.zip`（覆盖 `C:\red-platform-deploy`）并重新跑 `deploy.ps1`；但当前续命命令已等价完成部署，非必须。

### 步骤 8 — 问题排查：nssm `Can't open service!` 中断（2026-08-09）

> 用户反馈：粘贴续命命令后，脚本在 nssm 注册环节再次中断，红字报错：

```
nssm.exe : Can't open service!
所在位置 行:15 字符: 1
+ & $nssm stop $SvcName 2>$null
+ CategoryInfo          : NotSpecified: (Can't open service!:String) [], RemoteException
+ FullyQualifiedErrorId : NativeCommandError
```

**根因（已定位）**：

- nssm 在停止/删除一个**不存在的服务**时会输出 `Can't open service!`，且它把错误写到 **stdout 而非 stderr**，所以上一版命令里的 `2>$null` 没能屏蔽。
- 更关键：脚本开头设了 `$ErrorActionPreference = "Stop"`，原生命令返回非零退出码即被当成致命错误（NativeCommandError），脚本整体中断。
- 用户是全新部署，服务本就不存在，因此 `nssm stop` 必然触发该错。这是 nssm 的经典坑，部署脚本里同样存在（步骤 4 未判断服务是否存在就 stop/remove）。

**修复（两件事）**：

1. 续命命令改为：去掉 `$ErrorActionPreference="Stop"`；先用 `Get-Service -Name $SvcName -ErrorAction SilentlyContinue` 判断服务是否存在，**不存在就跳过 stop/remove**；nssm 输出只显示不中止，最后用健康检查确认成败。
2. 部署脚本 `deploy.ps1` 同步修复：nssm 注册块前后切换 `$ErrorActionPreference = "Continue"/"Stop"`，并对已存在的服务才执行 stop/remove。已重新打包 `red-platform-deploy.zip`（27.9 MB，已验证含守卫代码）。

**用户立即执行（修正版续命命令，粘贴到管理员 PowerShell）**：

```powershell
$InstallDir = "C:\red-platform"
$PORT = 80
$BASE_URL = "http://47.98.62.190"
$SvcName = "RedPlatform"
$nssm = Join-Path $InstallDir "nssm.exe"
if (-not (Test-Path $nssm)) {
    Write-Host "nssm not found, downloading..."
    $z = Join-Path $env:TEMP "nssm.zip"
    Invoke-WebRequest -Uri "https://nssm.cc/release/nssm-2.24.zip" -OutFile $z -TimeoutSec 120
    Expand-Archive -Path $z -DestinationPath (Join-Path $env:TEMP "nssm-tmp") -Force
    Copy-Item (Join-Path $env:TEMP "nssm-tmp\nssm-2.24\win64\nssm.exe") $nssm -Force
    Remove-Item $z, (Join-Path $env:TEMP "nssm-tmp") -Recurse -Force
}
$svc = Get-Service -Name $SvcName -ErrorAction SilentlyContinue
if ($svc) {
    & $nssm stop $SvcName 2>$null
    & $nssm remove $SvcName confirm 2>$null
    Start-Sleep 2
}
& $nssm install $SvcName (Join-Path $env:ProgramFiles "nodejs\node.exe")
& $nssm set $SvcName AppParameters "$InstallDir\server.js"
& $nssm set $SvcName AppDirectory $InstallDir
& $nssm set $SvcName AppEnvironmentExtra "PORT=$PORT" "BASE_URL=$BASE_URL"
& $nssm set $SvcName AppStdout "$InstallDir\logs\service.log"
& $nssm set $SvcName AppStderr "$InstallDir\logs\service.log"
& $nssm set $SvcName DisplayName "RedPlatform"
& $nssm set $SvcName Description "Red education platform"
& $nssm start $SvcName
New-NetFirewallRule -DisplayName "RedPlatform-$PORT" -Direction Inbound -Protocol TCP -LocalPort $PORT -Action Allow -ErrorAction SilentlyContinue
Start-Sleep 4
try { $h = Invoke-WebRequest -Uri "http://localhost:$PORT/api/health" -UseBasicParsing -TimeoutSec 10; Write-Host ("Health check OK: " + $h.StatusCode + " " + $h.Content) } catch { Write-Host ("Health check FAILED, see " + $InstallDir + "\logs\service.log") }
```

**预期结果**：不再出现 `NativeCommandError` 中断；最后输出 `Health check OK: 200 ...`。浏览器访问 `http://47.98.62.190` 应见平台首页。

### 步骤 9 — admin 登录保护实施（P0 安全，2026-08-09）

> 用户指定管理员密码 `86829114`，要求加登录保护、写清重启步骤、全程记录。

**要解决的问题（安全项）**：

- admin.html 是静态文件，任何人访问 `http://47.98.62.190/admin.html` 直接打开，无拦截。
- 审核接口 `POST /api/submissions/:id/review` 零校验，curl 直接改作品状态。
- 待审核/已拒绝作品数据 `GET /api/submissions?status=pending` 此前公开可读。
- 凭证不能写进前端 JS（源码可见）。

**实施方案（轻量，不引入新依赖）**：

- 后端 server.js：
  1. 引入 `crypto`；`const ADMIN_PASS = process.env.ADMIN_PASS || '86829114'`（默认密码，部署后可用环境变量覆盖，无须改代码）。
  2. 内存 session：`const adminSessions = new Map()`；`bearerToken()` 取请求头 `Authorization: Bearer <token>`。
  3. `requireAdmin` 中间件：无有效 token 返回 401。
  4. `requireAdminForNonPublic` 中间件：仅 `status=approved`（作品征集页公开）放行，其余需登录。
  5. 新增 `POST /api/admin/login`：校验密码→随机 token(24字节hex)→存 session→返回 token。
  6. `POST /api/submissions/:id/review` 挂 `requireAdmin`；`GET /api/submissions` 挂 `requireAdminForNonPublic`。
- 前端 admin.html：
  - 新增登录面板（密码框+按钮+错误提示），默认显示；审核面板默认隐藏。
  - 登录成功存 token 到 localStorage，切换显示审核界面。
  - `load()` 与 `review()` 带 `Authorization: Bearer <token>`；遇 401 自动清 token 退回登录框。
  - 增加"退出登录"按钮。页面 HTML 仍公开，靠 API 强制认证保证安全。

**知识点**：

- 静态文件服务(express.static)无法对单文件先鉴权再发，故采用"页面公开 + 数据/操作接口强制 token"的务实方案。
- token 存 localStorage + bearer 头，是 SPA 常见轻量鉴权，比把密码写进 JS 安全。
- 单密码 + 内存 session：重启服务清空所有登录态（需重登，可接受）。

**本地验证（助手环境实测）**：`node --check` 通过；本地 PORT=3100 起服务，curl 验证全部通过——错误密码401、正确密码200+token、无token读待审401、无token读已通过200、无token审核401、带token审核200。

**部署到服务器（用户执行）**：

- 本次改了 server.js（不只在 public），不能用 red-platform-public.zip，需单独传文件并重启服务。
- 传输：把 server.js 与 public/admin.html 传到 C:\red-platform\ 对应位置覆盖。
- 重启服务（见下"重启步骤"）。
- 验证：浏览器开 <http://47.98.62.190/admin.html> → 只显示登录框；输 86829114 进后台；未登录直接调接口被拦。

**重启步骤（服务器管理员 PowerShell 执行）**：

```powershell
# 方式一（推荐，nssm 服务名 RedPlatform）
Restart-Service RedPlatform -Force
# 等价写法：nssm restart RedPlatform

Start-Sleep 3
try { $h = Invoke-WebRequest -Uri 'http://localhost/api/health' -UseBasicParsing -TimeoutSec 10; Write-Host ('Health: ' + $h.StatusCode + ' ' + $h.Content) } catch { Write-Host '健康检查失败，查看 C:\\red-platform\\logs\\service.log' }

Get-Service RedPlatform
```

- 若提示服务名不存在，先 `Get-Service | Where-Object { $_.Name -like '*Red*' }` 确认实际服务名再替换。
- 重启后若仍是旧页面，浏览器硬刷新（Ctrl+F5）清缓存。

**已知限制 / 后续建议**：

- 密码 `86829114` 为弱密码，建议尽快在服务器设环境变量 `ADMIN_PASS` 为强密码（或改 server.js 默认值）并重启。
- 当前 http，token 明文传输可被截获；上线前建议上 HTTPS（阿里云免费 DV 证书 + 443）。
- 单管理员、无忘记密码机制，密码丢失需登服务器改环境变量/默认值。

### 步骤 9 附录 — HTTP 与 HTTPS 详解，以及"为何 token 明文会被截获、要上 HTTPS"

> 用户追加问题：HTTP 和 HTTPS 到底差在哪？为什么说"当前 http，token 明文传输可被截获"？为什么建议"上 HTTPS（阿里云免费 DV 证书 + 443）"？本节一次性讲清。

#### 1. HTTP 与 HTTPS 的核心区别

| 维度    | HTTP                                 | HTTPS                                  |
| ----- | ------------------------------------ | -------------------------------------- |
| 全称    | HyperText Transfer Protocol（超文本传输协议） | HTTP over TLS/SSL（加密的 HTTP）            |
| 端口    | 默认 **80**（本项目即 80）                   | 默认 **443**                             |
| 传输内容  | **明文**：URL、请求头、请求体（含密码、token）原样在网络上跑 | **加密**：在 HTTP 与 TCP 之间加一层 TLS，内容被加密成乱码 |
| 服务器身份 | 无验证，谁都能冒充你的服务器                       | 靠 **SSL 证书**验证服务器是真身，防钓鱼/伪造            |
| 浏览器提示 | 地址栏显示"不安全"或灰色                        | 地址栏显示小锁图标                              |
| 安全性   | 低                                    | 高                                      |

一句话：**HTTPS = HTTP + 加密层（TLS）+ 服务器证书**。没有这层加密，网上跑的数据就是"明信片"，谁经手谁都看得见。

#### 2. 为什么"当前 http，token 明文传输可被截获"

本项目 admin 后台的登录流程是：

1. 浏览器 → 服务器：`POST /api/admin/login`，请求体里带着密码 `86829114`（**HTTP 下这是明文**）。
2. 服务器返回 token（一串随机字符，如 `a1b2c3...`）。
3. 之后每次操作，浏览器都在请求头带 `Authorization: Bearer a1b2c3...`（**这个 token 也是明文**）。
4. 服务器凭这个 token 认定"你是管理员"，放行审核。

**问题就出在第 1、3 步的"明文"上。** 数据从用户电脑到阿里云服务器，中间要途经：

- 用户所在的局域网/路由器（公司、学校、家里 WiFi）；
- 运营商网络（电信/联通/移动）；
- 可能的多个中转节点。

只要其中**任意一个环节**被监听，攻击者就能用抓包工具（如 Wireshark、或者用 ARP 欺骗/钓鱼 WiFi）直接看到：

```
Authorization: Bearer a1b2c3d4e5f6...
```

或者登录时的：

```
{"password":"86829114"}
```

拿到 token 后，攻击者**不需要知道你的密码**，只要在自己的电脑上发一条：

```bash
curl -X POST -H "Authorization: Bearer a1b2c3d4e5f6..." \
     -H "Content-Type: application/json" \
     -d '{"status":"rejected"}' \
     http://47.98.62.190/api/submissions/s1/review
```

就能冒充管理员**通过或拒绝任意作品**。这就是"token 明文传输可被截获"的真实危害——步骤 9 加的登录框，在 HTTP 下只是"挡住了普通人"，挡不住会抓包的人。

> 注意：即使登录框做得很严，只要还是 HTTP，密码本身也在明文传，同样能被抓。登录保护（步骤 9）解决了"没口令就进"，HTTPS 解决的是"口令/token 在路上被偷"。两者是不同层面的防护，缺一不可。

#### 3. 为什么建议"上 HTTPS（阿里云免费 DV 证书 + 443）"

HTTPS 的两大作用正好堵住上面的洞：

- **加密**：TLS 把 token、密码等全部加密，中间人抓到的只是一堆乱码，无法还原。
- **身份认证**：SSL 证书证明"这个服务器确实是你的平台"，防止有人伪造一个假后台骗管理员输密码。

**阿里云免费 DV 证书**是什么：

- DV = Domain Validation（域名验证）证书，CA 只验证"你拥有这个域名"，不验证企业资质，所以**免费、申请快**（通常几分钟到几小时）。
- 阿里云 SSL 证书服务长期提供免费 DV 证书（如 DigiCert 免费版 / 阿里云自有证书），单域名、有效期 1 年，到期可续。
- 申请流程（控制台）：SSL 证书 → 购买/申请"免费 DV" → 填域名 → 用 **DNS 解析验证**或**文件验证**证明域名是你的 → 审核通过 → 下载对应服务器类型的证书（Nginx / Apache / IIS / Tomcat）。
- 证书下载后部署到服务器，并把网站从 80 切到 **443**（HTTPS 默认端口），同时在阿里云安全组入方向开放 **443**（见步骤 4 表格）。

**443 端口**：HTTPS 的专用端口，类比 80 之于 HTTP。开放 443 + 部署证书后，用户访问 `https://你的域名` 即走加密通道。

#### 4. 落实到本项目（当前卡点与做法）

- **当前状态**：server.js 用 `http` 监听 `PORT=80`，无证书、无域名 → 所以暂时只能用 HTTP，这正是步骤 9 说"token 明文可被截获"的原因。
- **前置条件（重要卡点）**：免费 DV 证书必须绑定**域名**，不能绑裸 IP。本项目目前是 `47.98.62.190`（无域名）。要上 HTTPS，需先：
  1. 注册一个域名（如 `red.example.com`）；
  2. 因服务器在**中国大陆**，域名需完成 **ICP 备案**才能解析到国内服务器对外服务；
  3. 把域名解析到 `47.98.62.190`，再用该域名申请免费 DV 证书。
- **服务端部署 HTTPS 的两种做法**：
  - 做法 A（推荐，反向代理）：在 Windows Server 上用 **IIS 绑定证书 + 反向代理**（或装 **Nginx for Windows** 终结 TLS），由它对外提供 443 的 HTTPS，再把请求转发给本地的 Node（`http://127.0.0.1:80` 或 3000）。Node 本身不用改证书逻辑，最省事。
  - 做法 B（Node 直连）：改 server.js 用 `https` 模块，加载证书 `cert.pem` + `key.pem`，直接监听 443（需管理员权限、安全组开 443）。改动较大，不推荐初期。
- **结论**：上 HTTPS 属于 P2 待办。在域名/备案就绪前，先用步骤 9 的登录保护挡住"无口令访问"，并**避免在公共 WiFi 下管理后台**；域名备案完成后，再走"阿里云免费 DV 证书 + 443 + 反代"完成全链路加密。

### 步骤 10 — 每次开机后如何启动（2026-08-15）

> 用户问：项目每次开机后怎么启动？

**结论：无需手动启动。** 项目已通过 NSSM 注册为 Windows 服务 `RedPlatform`，启动类型为**自动（Automatic）**。操作系统开机后，Windows 服务管理器会自动拉起 Node 进程并监听 80 端口，外部即可直接访问，不用人去点。

**原理**：步骤 7/8 的部署用 `nssm install RedPlatform ...` 把项目注册成服务；nssm 默认启动类型即"自动"，故开机自启。服务实际执行 `node C:\red-platform\server.js`（带环境变量 `PORT=80`、`BASE_URL=http://47.98.62.190`），运行日志写入 `C:\red-platform\logs\service.log`。

**A. 开机后自动验证（可选，确认它起来了）**

- 浏览器访问 `http://47.98.62.190` 能打开 = 正常。
- 或在服务器**管理员 PowerShell**：
  ```powershell
  Get-Service RedPlatform          # Status 应为 Running
  netstat -an | findstr :80       # 应看到 0.0.0.0:80 LISTENING
  ```

**B. 万一没自动起来，手动启动（三选一）**

```powershell
# 方式1（PowerShell，推荐）
Start-Service RedPlatform
# 或重启（同时用于改完配置后生效）
Restart-Service RedPlatform -Force

# 方式2（nssm 自带命令）
nssm start RedPlatform

# 方式3（图形界面）
# Win+R → 输入 services.msc → 找到 RedPlatform → 右键"启动"
```

**C. 常见问题与排查**

- 启动后网页仍打不开：先看 `C:\red-platform\logs\service.log` 末尾报错。最常见是 **80 端口被占用**（如 Windows 自带的 IIS 默认站点占了 80），需停掉占用程序或把项目 `PORT` 改掉。
- 确认/修正启动类型：
  ```powershell
  Get-Service RedPlatform | Select Name, StartType   # 应为 Automatic
  Set-Service RedPlatform -StartupType Automatic     # 若不是，手动设为自动
  ```
- ECS 实例层面提醒：若阿里云控制台把实例**停止**（不是重启），OS 不会开机，需先在控制台"启动实例"；若是系统重启（实例保持运行），服务照常自启，无需额外操作。

### 步骤 11 — C++ 闯关小程序封装为可分发 Windows 程序（2026-08-16，路线 B 已确认，待用户发 exe）

> 用户提供源码 `D:\文档软件\c语言代码\三下乡\三下乡\三下乡.cpp`，要求把它封装成"双击即用"的分发包，供平台「C++ 资源包」下载。本步骤先把方案与每一步写清，**待用户确认后再执行**。

#### 1. 源码分析（已读源码，关键事实）

- **图形库**：`#include <graphics.h>` → 用的是 **EasyX**（Windows 专属 2D 图形库）。`#include <windows.h>` → Windows 专属。**因此该程序只能在 Windows 编译/运行，无法跨平台。**
- **单文件**：整个游戏就这一个 `.cpp`，无外部头文件、无第三方数据文件。
- **题目硬编码**：30 道题（3 关 ×10 题）直接写在 `initGameData()` 里，**游戏不从任何外部文件读取题目**。→ 这意味着：
  - 下载区的 `longmarch-question-bank.docx`（党史题库文档）与游戏是**两套独立东西**：docx 只是给师生看的"纸质/电子讲义"，游戏不会去读它。
  - 若以后想改游戏里的题，必须改 `.cpp` 源码并**重新编译**，光改 docx 没用。
- **字体依赖**：`settextstyle(..., "微软雅黑")` → 目标电脑需有"微软雅黑"字体（中文 Windows 10/11 默认自带，机房通常具备）。
- **交互**：鼠标点击关卡/选项/提交，800×600 图形窗口，关窗口即退出；排行榜仅内存、不落盘。
- **无外部网络/写文件**：纯本地运行，绿色便携，不写注册表、不联网。

#### 2. 封装目标产物

一个 `cpp-longmarch-win.zip`，内含：

- `长征党史闯关.exe`（编译产物，双击即玩）
- `三下乡.cpp`（源码，便于老师二次编译/查阅）
- `使用说明.txt`（3 关说明、积分勋章规则、关闭窗口退出）

> 文件名沿用 `cpp-longmarch-win.zip`，与 `server.js` 中 `downloads[0].fileUrl` 一致 → **无需改路由**，覆盖服务器 `downloads/` 即可。

#### 3. 编译路线（两条，待用户选）

**路线 A — 在本助手环境用 VS2022 + EasyX 编译（全自动）**

- 已探测确认：本机装有 **Visual Studio 2022 Community**，且其 `VC\Auxiliary\VS\include\graphics.h` 存在 → **EasyX 已随 VS 就绪**；缺 g++/gcc，但有 MSVC 工具链（`cl.exe`，需先加载 VS 环境）。
- 草稿命令（执行时按实际 lib 名微调）：
  ```bat
  call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
  cd /d "D:\文档软件\c语言代码\三下乡\三下乡"
  cl /EHsc /MT /Fe:长征党史闯关.exe 三下乡.cpp easyxw.lib user32.lib gdi32.lib
  ```
  - `/MT`：静态链接运行库，目标机房**不缺 VC++ 运行库也能跑**。
  - x64 目标（当前机房多为 64 位）；EasyX 的 x64 库名需执行时确认（常见 `easyxw.lib`，若为 `easyx.lib` 则改之）。
  - ⚠️ **编码风险**：源码文件带 UTF-8 BOM，MSVC 会按 UTF-8 解读；而 EasyX 的窄字符 `outtextxy` 默认按系统 ANSI(GBK) 渲染中文，可能出现**乱码**。规避办法：编译时不加 `/utf-8`，让 MSVC 按本机默认代码页(936/GBK)处理；若仍乱码，则改用路线 B。
  - ⚠️ **显示无法在此环境验证**：本环境无图形桌面，编译出的 exe 我只能确认"是有效 Windows 程序、能启动、不秒退"，**中文画面是否正常需你在 Windows 上最终确认**。

**路线 B — 用户本地编译好，把 .exe 发我（最稳，推荐）**

- 你那边本就能跑这个程序（"C++ 资源包已拥有"），直接在你常用的 IDE（VS / Dev-C++ + EasyX）里 **Release / x64** 编译，去项目输出目录找到 `.exe` 发我即可。
- 优点：完全绕开编码/显示意外，拿到的是你已验证能正常显示中文的成品。
- 我收到后只做：放源码+exe+说明进 zip → 规则命名 → 部署。

**✅ 用户已确认走「路线 B」**：由你本地编译，把 .exe 发我，我负责打包 + 部署。路线 A（我编译）暂不采用。详见 §4 步骤（已按路线 B 落实）。

#### 4. 待确认后执行的详细步骤（路线 A / B 共用后半段）

1. 【已完成 2026-08-16】取得 exe：走路线 B，用户本地 VS 编译出 `三下乡.exe`（x64 Release，92KB），路径 `D:/文档软件/c语言代码/三下乡/x64/Release/三下乡.exe`，已重命名为 `长征党史闯关.exe`。
2. 【已完成 2026-08-16】编写 `使用说明.txt`（运行环境 / 三关玩法 / 积分勋章 / 退出说明，已写入包内）。
3. 【已完成 2026-08-16】打包：将 `三下乡.cpp` + `长征党史闯关.exe` + `使用说明.txt` 压缩为 `cpp-longmarch-win.zip`（Python zipfile，实测 48KB），已放入 `D:\MiMo\Code\WorkWeb\red-platform\downloads\`。
4. 【已完成 2026-08-16】更新 `server.js` 中 `downloads[0].size` 由占位 `12.4 MB` 改为实测 `48 KB`。
5. [待用户执行] 部署到服务器：把 `cpp-longmarch-win.zip` 覆盖上传到 `C:\red-platform\downloads\`（**静态文件，无需重启服务**）。
6. [待用户验证] 验证：`http://47.98.62.190/downloads/cpp-longmarch-win.zip` 能下载、大小正确；用户本地双击 exe 中文画面正常。

#### 5. 风险与注意（已预判）

- **编码乱码**（仅路线 A）：见 §3 规避说明；若在我这编译出问题，直接转路线 B。
- **32/64 位**：统一打 **x64**（机房主流）；若某机房是 32 位老机，再补一个 x86 版。
- **字体缺失**：个别纯净版系统无微软雅黑会 fallback，题目仍可显示但字体不同，非致命。
- **杀软误报**：部分杀软可能拦 exe，必要时加白名单；属个别现象。

#### 6. 顺带可做的增值（可选，待确认）

- 既然 30 道题已硬编码在源码里，我可以把这 30 题**抽取成一份结构化题库**（与游戏一致），直接作为 `longmarch-question-bank.docx` 的内容给你——这样下载的“党史题库文档”和游戏里的题完全对得上。是否要做，等你定。

#### 7. 下载链路说明（平台如何把 exe 递给用户）+ 用户运行环境要求

**下载链路（已对照代码确认）**

- 后端：`server.js:86` `app.use('/downloads', express.static(downloadsDir))` 把 `downloads/` 目录开放为静态文件下载；`cpp-longmarch-win.zip` 对应 URL 即 `http://47.98.62.190/downloads/cpp-longmarch-win.zip`，浏览器访问即触发下载（无需额外接口）。
- 前端：`cpp.html` 加载时 `fetch('/api/downloads')` 取清单；`server.js:195` 的 `/api/downloads` 返回 `downloads` 数组（含 d1 的 `fileUrl: '/downloads/cpp-longmarch-win.zip'`）；页面渲染出“长征党史闯关小程序（Windows版）”卡片 + “下载”按钮（`<a href="…zip" download>下载</a>`，cpp.html:88）。
- 用户流程：打开 `cpp.html` → 点“下载” → 浏览器保存 zip → **在本机解压** → **双击 exe** → 游戏在用户本地 Windows 运行。
- 关键认知：该游戏是 Windows 桌面程序（EasyX），**不能在浏览器里跑、不能在服务器上跑**；服务器只负责“分发文件”（类网盘角色），运行发生在用户自己的电脑上。

**用户端运行环境要求（明确结论）**

- ✅ **不需要任何编译环境 / 开发工具**：用户拿到的是已编译的 exe，双击即用，不必装 VS、Dev-C++、gcc 等；也不需要配置任何编译环境。
- ✅ **必须是 Windows**（Win7/10/11，以 64 位为主）：EasyX + `windows.h` 决定只能跑 Windows，macOS / Linux 无法运行。
- ⚠️ **VC++ 运行库**：若编译为 Release 动态链接（编译器默认），部分老机器可能缺 Visual C++ 2015-2022 运行库，导致双击无反应；`使用说明.txt` 会写明“若打不开请安装 VC++ 运行库”，并在 zip 中附提示。若编译时加 `/MT` 静态链接则可免此依赖（路线 A 已规划 `/MT`；路线 B 建议你在 IDE 中设为“静态链接运行库 MT”更佳）。
- ⚠️ **字体**：需“微软雅黑”（中文 Win10/11 默认自带，机房通常具备）；个别纯净版系统无此字体会 fallback 到其他中文字体，题目仍可显示，非致命。
- ⚠️ **图形界面 + 鼠标**：需要桌面环境、显示器与鼠标操作（游戏用鼠标点击关卡/选项）。

#### 8. 执行记录（2026-08-16，分发包已生成）

- 用户本地用 VS 编译出 `三下乡.exe`（x64 Release，92KB），路径 `D:/文档软件/c语言代码/三下乡/x64/Release/三下乡.exe`。
- 助手在本环境完成打包：复制 exe 重命名为 `长征党史闯关.exe` + 源码 `三下乡.cpp` + 新写 `使用说明.txt`（运行环境 / 三关玩法 / 积分勋章 / 退出说明），用 Python zipfile 打成 `cpp-longmarch-win.zip`（实测 48KB），放入本地 `D:\MiMo\Code\WorkWeb\red-platform\downloads\`。
- 同步将 `server.js` 中 `downloads[0].size` 由占位 `12.4 MB` 修正为实测 `48 KB`。
- 编译方式按用户确认的「路线 B」（用户本地编译、发 exe 给我），未在本环境重编译，无编码/显示风险。
- 待用户将 `cpp-longmarch-win.zip` 覆盖上传至服务器 `C:\red-platform\downloads\`（静态文件，无需重启），即可在 `http://47.98.62.190/cpp.html` 下载使用。

### 步骤 12 — 配套资源接入：党史题库 docx + 课堂教程 PDF（2026-08-16）

#### 1. 配套党史题库（用户提供真实文件）

- 用户提供 `red-platform\longmarch-question-bank.docx`（根目录），即平台「配套党史题库」真实内容。
- 内容核对（tencent-local-office-edit 读取）：分**题库一（初级）/ 题库二（中级）/ 题库三（高级）**&#x4E09;套卷，覆盖花山寨、何家冲、大别山精神、红绿融合文化；含单选 + 简答，**每题附加粗答案/参考答案**，格式规范，已满足素材清单对题库的要求。
- 修改动作：用 tencent-local-office-edit 在文档开头插入封面标题「长征·大别山红色党史题库（配套《长征党史闯关》程序）」+ 配套说明段；**另存至 `downloads/longmarch-question-bank.docx`（17KB）覆盖占位**，使 cpp.html 的「配套党史题库」下载项生效。
- 同步 `server.js` `downloads[1].size` 由占位 `320 KB` 修正为 `17 KB`。
- 题库为静态文件，上传/覆盖 `downloads/` 后**无需重启服务**。

#### 2. 课堂使用教程 PDF（助手生成，待用户审核后填充）

- 用户要求：自己写一份课堂教程 PDF 给他看，确认后再填充到平台。
- 生成方式：Python `fpdf2`（managed venv）+ 系统黑体 `C:/Windows/Fonts/simhei.ttf`（解决中文嵌入）；脚本 `D:\MiMo\Code\WorkWeb\gen_tutorial.py`。
- 产物：`red-platform\cpp-classroom-guide.pdf`（60KB），含七章：教程目标 / 适用对象与课时 / 环境与准备 / 游戏玩法速览 / 课堂组织建议 / 常见问题 FAQ / 延伸活动。
- **当前状态**：已生成在本地项目根目录，供用户预览审核；用户确认后，我再复制到 `downloads/cpp-classroom-guide.pdf` 覆盖占位、并把 `server.js` `downloads[2].size` 由 `1.1 MB` 修正为实际值。
- 注：黑体缺项目符号 `•` 字形，列表符已改用 `-`；其余中文/标点/带圈数字（①②③）均正常渲染。

#### 3. PDF 格式对齐微调（2026-08-16，按用户反馈调整）

**问题**：初版 `cpp-classroom-guide.pdf` 列表项直接把 `-  ` 拼在文本里交给 `multi_cell`，导致长条换行时项目符号与内容一起断开，第二行顶到左边界；中文+数字/ASCII 交界处断行 awkward，出现“C++ 单独留行末”“句号孤行”等不对齐现象。

**修复内容（`gen_tutorial.py`）**：

1. **真正的悬挂缩进**：先 `cell` 输出 `-`，再用 `set_x` 把正文固定在缩进位置（24mm），`multi_cell` 宽度固定为 `168mm`；换行后文本仍从缩进位置开始，不再回退到左边界。
2. **统一正文区域**：页眉、页脚、正文、分隔线全部基于常量 `TEXT_X=18`、`TEXT_W=174` 计算，保证标题线与正文左右严格对齐。
3. **封面位置与行距**：标题字号加大到 24pt、行高 15mm、起始 y=70mm，视觉更居中；正文行高 `LINE=6.8`、列表项间距 `1.2`，阅读更舒展。
4. **文案拆分/手动断行**：把过长的列表项拆短，避免 C++/Visual C++ / 数字-汉字交界处 awkward 断行；对“思政融入”一条手动插入 `\n`，避免句号孤行。
5. **消除构建警告**：`ln=0` 改为 `new_x=XPos.RIGHT, new_y=YPos.TOP`（fpdf2 新 API）。

**验证**：用 `pymupdf` 逐页渲染为 PNG 检查；确认第一、二页列表项全部悬挂缩进对齐、无孤行标点后，再把 `cpp-classroom-guide.pdf` 复制到 `downloads/`。

#### 4. 资源传输包（2026-08-16，待用户上传服务器）

- 三样真实资源均已在本地 `D:\MiMo\Code\WorkWeb\red-platform\downloads\` 就绪：
  - `cpp-longmarch-win.zip`（48KB：exe+源码+说明）
  - `longmarch-question-bank.docx`（17KB：初级/中级/高级三卷，含答案）
  - `cpp-classroom-guide.pdf`（57KB：六章教程，已删延伸活动章）
- 助手已打包为 **`D:\MiMo\Code\WorkWeb\red-platform-cpp-resources.zip`**：zip 内**扁平存放三文件**（无子目录），用户解压到服务器 `C:\red-platform\downloads\` 即直接覆盖、不会嵌套。
- 同步把 `server.js` 中 `downloads[2].size` 由 `60 KB` 校准为实测 `57 KB`（d1=48KB、d2=17KB 此前已校准）。⚠️ **`server.js` 的 size 显示要生效，需把最新 `server.js` 也传到服务器并重启服务一次**；仅覆盖 downloads 三文件不影响下载，只是 cpp 页显示的大小可能仍是旧占位值。
- 此三文件为静态资源，**仅覆盖 `downloads/` 无需重启服务**；下载即可见。

### 后续待办（用户执行后回填）

- [x] 已完成：admin.html 加登录保护（步骤 9）
- [x] 已完成：C++ 资源包真实文件（程序+题库+教程，步骤 11-12）
- [ ] **待执行**：将 `red-platform-cpp-resources.zip` 覆盖上传到服务器 `C:\red-platform\downloads\`（静态文件，无需重启）
- [ ] 待执行（可选）：把最新 `server.js` 传到服务器并重启服务，使 cpp 页显示大小 48/17/57KB 生效
- [ ] 回填：实际部署是否成功、访问 URL、健康检查结果
- [ ] 回填：是否转为 EIP、安全组 80 是否开放
- [ ] 待办：替换真实视频（建议 OSS 外链）

### 步骤 13 — 资源库视频弹窗播放器改造（2026-08-16，前端框架就绪）

**背景**：用户选定“模块一·6 条视频”为下一部分。核对 `server.js` 的 `resources`（r1–r6）发现每条仅有占位 `videoUrl: '#'`，标题/分类/版本（AI数字人/真人实拍）/简介框架已搭好；前端 `resources.html` 的 `play()` 原为 `alert` 占位，不会真播放。

**改造内容**：

1. `resources.html`：新增 `#videoModal`（独立弹窗，含 `#videoTitle`/`#videoBox`）；`load()` 将数据存入全局 `all`；`play(id)` 改为：从 `all` 取该条，若 `videoUrl` 为 `'#'` 提示“暂未上线”，否则按 URL 自动选择播放方式——`.mp4/.webm/.ogg` 直链用 `<video controls autoplay>`，其余（腾讯视频/B站等嵌入页）用 `<iframe allowfullscreen>`；`closeVideo()` 清空 `videoBox` 以停止播放。
2. `style.css`：新增 `.video-modal`（max-width 760px、左对齐）与 `.video-box`（黑底圆角容器），复用 `.modal`/`.modal-mask.show` 基础样式。

**验证（本地起服务 3101）**：`GET /resources.html` → 200，页面含 videoModal/videoBox/play 结构；`GET /api/resources` 返回 6 条（r1–r6）。前端渲染逻辑受限于无浏览器控制台，未做端到端播放验证，待真实地址填入后由用户在浏览器确认。

**待用户提供**：6 条视频的播放地址（及形式：OSS mp4 直链 / 腾讯视频等嵌入码 / 本地文件托管）。拿到后填入 `server.js` 的 `videoUrl` 并重启服务生效（前端仅改 public，无需重启；server.js 改后需重启）。

### 步骤 14 — 资源库布局改版：红绿茶文化→茶文化(单条)、视频/图库双大类、图片网格、二维码手机可扫（2026-08-16）

**用户需求**：

1. 界面「红绿茶文化」字样改为「茶文化」，且茶文化只保留 1 条视频（原 r5+r6 两条合并为 1 条）。
2. 分类栏改为「视频」「图库」两大顶级类，向下再分子类；图库需展示 6–10 张图片、自上而下整齐排列。
3. 视频来源两种：跳转外链 + 上传服务器，混合使用；并问「用户能否扫码在手机上查看视频与资源」。

**改动清单**：

- `server.js`：
  - `resources` 默认数据删除原 r6（茶乡红色故事），r5 改为单条茶文化：`{id:'r5',title:'茶文化：一片茶叶里的红色记忆',category:'teaculture',version:'real',videoUrl:'#',desc:'…'}` → 视频总数由 6 变 5。
  - 新增静态目录 `videos/`（服务器托管视频）与 `gallery/`（图库图片）；`app.use('/videos',…)`、`app.use('/gallery',…)`。
  - **关键修复·二维码域名**：原 `qrcode` 接口写死 `BASE_URL`(默认 localhost)，手机扫了打不开。改为按实际访问域名生成：`proto = req.secure||x-forwarded-proto ? https : http`；`host = req.get('host') || BASE_URL`；`target = ${proto}://${host}/resources.html?rid=${id}`。→ 手机扫码直接打开该资源页，页面读 `?rid=` 自动弹出播放（resources.html 已加 `switchTop('video')` 后 `play(rid)` 逻辑）。
- `resources.html`：
  - 顶部新增 `tabs.big` 切换：`视频 / 图库`（`data-top`）。
  - 视频区 `#videoSection`：保留「长征/大别山/茶文化」子分类 + 版本筛选 + 卡片网格（沿用原播放器）。
  - 图库区 `#gallerySection`（默认隐藏）：「全部/长征/大别山/茶文化」子筛选 + `.gallery-grid` 8 张图片网格（数据内嵌 `GALLERY` 数组，6–10 张可扩展）。图片 `onerror` 时显示「图片待上传」占位（用户把图放入服务器 `/gallery/` 即自动显示）。
  - `switchTop(top)` 切换两区显隐并加载对应数据。
- `style.css`：新增 `.tabs.big`（大号胶囊）、`.gallery-grid`（2 列整齐网格）、`.g-card`/`.g-thumb`(4:3 裁切)/`.g-ph`(待上传占位)/`.g-meta` 样式；图库标题用已定义的 `--red-ink`（原内联 `var(--pine)` 未定义，已统一改用 `--red-ink`）。
- 同步：`red-platform-public/public/resources.html` 与 `style.css` 已复制最新版（用户引用该目录）。

**验证（本地起服务 3211，删除旧 db.json 让默认数据生效）**：

- `GET /resources.html` → 200；关键元素 `topTabs`/`gallerySection`/`galleryList` 均存在(=3)。
- `GET /api/resources` → 5 条；`?category=teaculture` → 1 条（标题「茶文化：一片茶叶里的红色记忆」）；`?category=dabie` → 2 条。
- 二维码接口（`Host: 47.98.62.190` 模拟手机访问）→ 200、`image/png`、size 2146B；编码链接应为 `http://47.98.62.190/resources.html?rid=r1`（域名随访问地址自适应，非写死 localhost）。
- `/gallery/cz1.jpg` → 404（目录空，预期；放入图片后正常）。

**⚠️ 部署到服务器的关键注意（易漏）**：

1. 本改动了 `server.js` → **必须重启服务**：`Restart-Service RedPlatform -Force`。
2. **必须删除服务器 `C:\red-platform\data\db.json` 再重启**：lowdb 的 `defaults()` 不会覆盖已有数组，若不删，线上仍是 6 条视频、茶文化 2 条。删除后重启即应用新的 5 条/茶文化单条（代价：demo 投稿/帖子也被重置，目前均为示例数据，可接受）。
3. 前端 `resources.html`/`style.css` 走静态更新：用 `red-platform-public.zip` 解压覆盖 `C:\red-platform\public\`（或 `update-public.ps1`）。
4. 新建目录：`videos/`、`gallery/` 首次启动会自动创建；若服务一直运行，可手动 `mkdir`。视频放 `C:\red-platform\videos\xxx.mp4`，图库存 `C:\red-platform\gallery\xxx.jpg`。
5. **手机扫码结论（回答用户问题）**：能。视频混合来源（外链 iframe + 服务器 `/videos/*.mp4`）在 `play()` 中按扩展名自动分流，`<video>`（服务器直链）与 `<iframe>`（外链）均可在手机浏览器播放；二维码现编码公网地址，扫码直达并自动播放。注意：腾讯/B站等外链在手机端可能限制 iframe 嵌入或跳转 App，若要保证移动端稳定播放，建议优先上传 mp4 到 `/videos` 或用直链 mp4；服务器托管视频会走出网流量（华东1≈0.8元/GB），小范围使用无虞。

**待用户提供**：①6 条视频地址（外链或 `/videos/` 路径）；②6–10 张图库图片（命名对应 `GALLERY` 数组 `src`，放入服务器 `gallery/`）。

---

## 步骤 15 — 资源库主题整改（长征→重走长征路 / 大别山→大别山往事）【2026-08-16】

**用户要求**：

1. 主题「长征」→ **重走长征路**，该系列版本全部为 AI 数字人，共 **4 个视频**；四个渐变封面图统一显示文字「重走红二十五军长征路」。四期标题与简介：
   - 第一期：花山寨定策 ／ 由 AI 数字人讲述北上开辟新的革命根据地，适合小学课堂科普。
   - 第二期：红二十五军正式出征 ／ 由 AI 数字人讲述"从古银杏树下走出的长征路"。
   - 第三期：英雄母亲何大妈 ／ AI 数字人解读"何大妈与红军战士的军民情谊"。
   - 第四期：寻访北安茶场 ／ 跟寻 AI 数字人探寻一段藏在大别山茶山间的红色往事。
2. 主题「大别山」→ **大别山往事**，版本全部为 AI 数字人，共 **6 个视频**（用户只给数量未给标题，先用 6 个贴合大别山史实、AI 数字人口径的**草稿标题**占位，待用户确认替换）。
3. 注意对应的分类修正（CAT 映射、筛选标签、说明文案、首页文案同步）。

**改动**：

- `server.js`：`resources` 默认值重做——`changzheng` 4 条(全 ai，带 `series:'重走红二十五军长征路'`)、`dabie` 6 条(全 ai)、`teaculture` 1 条(real，保留)。共 11 条。
- `public/resources.html`：
  - `CAT` 映射：`changzheng:'重走长征路'`、`dabie:'大别山往事'`、`teaculture:'茶文化'`。
  - 视频/图库筛选标签：「长征→重走长征路」「大别山→大别山往事」。
  - 说明文案「覆盖重走长征路、大别山往事、茶文化」。
  - 卡片封面模板：有 `series` 字段则显示系列名（4 个长征卡显示「重走红二十五军长征路」），否则显示 分类+版本。
- `public/index.html`：模块1 文案同步「覆盖重走长征路、大别山往事、茶文化」。
- `public/css/style.css`：本步骤无新增（上一步已补 `--pine` 指向 `--red-ink`，标题显红）。
- 同步：`red-platform-public/public/{resources.html,index.html}` 已复制最新版。

**验证（本地 4321，删除 db.json 重启）**：

- `GET /api/resources` → 11 条；`?category=changzheng` → 4 条且全 ai、series 均=重走红二十五军长征路；`?category=dabie` → 6 条且全 ai。
- `resources.html`/`index.html` → 200；二维码接口 r1 → 200 image/png。

**⚠️ 部署（同步骤14 注意1/2/3）**：改了 `server.js` → 重启 + **删服务器 `C:/red-platform/data/db.json` 再重启**（否则 lowdb 不覆盖旧数组，线上仍是旧分类/旧条数）；前端走 `red-platform-public.zip` 覆盖 `public/`。

**待确认/待补**：

- 大别山往事 6 个视频的**真实标题与简介**（当前为草稿，用户发来即替换 server.js 对应 r5–r10）。
- 图库 `gallery/` 图片当前为预览占位（cz1-3/db1-3/te1-2），且 cz 系列原对应"湘江/遵义/雪山"（中央红军长征），与新主题"红二十五军长征路"史实不符，建议后续按新主题替换图库图片与 `GALLERY` 数组文案。

---

## 步骤 16 — 部署任务重启：全量更新包（2026-08-17）

> 背景：服务器已初次部署并常驻（RedPlatform 服务，步骤 7/8/9 已完成），但步骤 11–15 的本地改动（C++ 资源包、图库、主题整改 11 条视频、二维码域名修复、videos/gallery 静态目录）尚未推上服务器。用户要求"重启部署任务"，并把详细流程给出。大别山往事 6 个真实标题用户暂未提供，按草稿占位先部署。

**本地准备（助手已完成）**：

- 校验 `server.js` 依赖仅为 express/lowdb/multer/qrcode + 内置 path/fs/crypto，服务器 node_modules 已具备，无需重装。
- 制作**全量更新包** `D:\MiMo\Code\WorkWeb\red-platform-update.zip`（302KB，20 条目）：
  - `server.js`（最新，含步骤 9–15：admin 保护、11 条资源、二维码域名自适应、/videos、/gallery）
  - `public/`（6 页面 + css/style.css，8/16 最新）
  - `downloads/`（cpp-longmarch-win.zip 48KB / longmarch-question-bank.docx 17KB / cpp-classroom-guide.pdf 57KB）
  - `gallery/`（8 张预览占位图 cz1-3/db1-3/te1-2，待用户换真实照片）
  - `update.ps1`（停服务→同步 server.js/public/downloads/gallery→删 data/db.json→启服务→健康检查）
- 同步脚本逻辑：因改了 server.js，必须**删服务器 db.json 再重启**以应用新 defaults（lowdb 不覆盖旧数组）。

**服务器执行（用户做，详见下方"详细流程"）**：

1. 传 `red-platform-update.zip` 到服务器（RDP 驱动器映射 / Workbench 文件助手）。
2. 解压到 `C:\red-platform-update`。
3. 管理员 PowerShell：`cd C:\red-platform-update` → `powershell -ExecutionPolicy Bypass -File .\update.ps1`。
4. 健康检查 + 浏览器验证（首页、资源库 11 条、C++ 下载三件套、admin 登录保护）。

**⚠️ 注意**：

- 删 db.json 会重置示例投稿/帖子（均为示例数据，可接受）。
- videos/ 为空：资源页视频当前点开提示"暂未上线"（videoUrl:'#'），待用户给地址。
- gallery/ 为占位图，待用户替换真实照片。
- 大别山往事 6 标题为草稿占位，后续替换 server.js r5–r10 后重跑 update.ps1 即可。
- 仍受安全组限制：助手无法直接连服务器，全流程由用户在本人 RDP 会话执行。

### 步骤 16 补 — 图库布局改版 v2（纯图片墙 + 放大 + 下载，2026-08-17）

> 用户新要求：取消图库主题文字介绍，仅展示图片；图片支持点击放大预览与下载；重走长征路 6 张、大别山往事 6 张、茶文化 4 张（共 16）。

**改动（resources.html + style.css）**：

- `GALLERY` 数组扩为 16 条：`cz1-6`(changzheng) / `db1-6`(dabie) / `te1-4`(teaculture)，**去掉 title/note 字段**（仅 cat+src）。
- `loadGallery()` 渲染改为：仅 `<img>` + 点击 `openImg(src)` 放大弹窗 + 悬浮"⬇ 下载"角标(`<a download>`)。删 `.g-meta` 文字区。
- 新增 `#imgModal`（图片放大预览弹窗）：`openImg/closeImg`，点击遮罩关闭，含"下载原图"按钮。
- `style.css`：`.gallery-grid` 改 `repeat(auto-fill, minmax(190px,1fr))` 自适应网格；`.g-thumb` 加 `cursor:pointer` 与 hover 放大；新增 `.g-dl` 下载角标（桌面 hover 显、触屏常显）；新增 `.img-modal` 弹窗样式（图片 max-height:80vh、底部下载/关闭）。

**占位图**：`gallery/` 重生成 16 张带标签占位图（cz1-6 红 / db1-6 绿 / te1-4 茶绿），标签写清"占位图 czX.jpg / 替换为真实照片即可生效"。

**已重建 `red-platform-update.zip`**（28 条目，含新 public + 16 占位图 + server.js + downloads + update.ps1）。`update.ps1` 已含同步 gallery/。

**用户后续操作（无需我再改源码的前提）**：把真实照片按文件名放入服务器 `C:\red-platform\gallery\`：

- 重走长征路 6 张 → `cz1.jpg … cz6.jpg`
- 大别山往事 6 张 → `db1.jpg … db6.jpg`
- 茶文化 4 张 → `te1.jpg … te4.jpg`  
  覆盖占位图后浏览器硬刷新即显示（gallery 为静态目录，免重启）。若用户用其他文件名，发清单给我改 GALLERY 数组 src 即可（一行一处）。

---

## 步骤 17 — 大别山往事文案替换 + 视频接线 + 图库/视频素材就位（2026-08-17）

**用户要求**：把大别山往事 6 个标题文案依次替换为真实文案（老区来信 / 革命家书 / 森林中的红军医院 / 雪山草地行军记 / 回顾长征 / 列宁号），版本全部 AI 数字人；6 个渐变封面文字统一显示「大别山往事」；gallery/videos 素材用户已本地备好，待完成后给茶文化视频链接替换。

**改动**：

- `server.js` resources 默认值：
  - `dabie` r5–r10：标题/desc 全部替换为真实文案；均加 `series:'大别山往事'`、`version:'ai'`、`videoUrl` 接线（r5→`/videos/1.mp4` … r10→`/videos/6.mp4`）。
  - `changzheng` r1–r4：补 `videoUrl`（r1→`/videos/01.mp4` … r4→`/videos/04.mp4`）。
  - `r11` 茶文化：`videoUrl` 仍为 `'#'`（待用户给外链）。
- `gallery/`：用户已放真实图（cz1-6 / db1-6 / te1-4）；db1-6 原为大写 `.JPG`，已重命名为小写 `.jpg` 以匹配 GALLERY 数组（cz/te 本就小写）。
- `red-platform-update-staging/update.ps1`：新增同步 `videos/` 逻辑（Test-Path videos 则 robocopy）。
- 重打 `red-platform-update.zip`（**25MB，54 条目**）：含 server.js/public/downloads/gallery(真实图)+update.ps1；**不含 videos/**（10 个 mp4 约 390MB，打包易触发沙箱中断，故分离）。

**本地校验（4321，删 db.json 重启）**：`/api/resources` 共 11 条；dabie 6 条标题正确、`series=大别山往事`、`videoUrl=/videos/1-6.mp4`；`gallery/db1.jpg`→200；`videos/1.mp4`→200 video/mp4。

**部署（用户做）**：

1. 传 `red-platform-update.zip` 到服务器解压 `C:\red-platform-update`，管理员 PowerShell 跑 `update.ps1`（同步代码+gallery、删 db.json、重启；含 videos 同步分支）。
2. 视频单独处理：把本地 10 个 mp4（01-04=长征、1-6=大别山）拷到服务器 `C:\red-platform\videos\`（静态目录，丢入即生效，免重启）；或解压后先放入 `C:\red-platform-update\videos\` 再跑脚本。
3. 验证 11 条视频可播、16 图可看。

**⚠️ 待确认/待补**：

- 【待确认】视频文件↔标题顺序为假设：01-04.mp4=长征1-4期顺序、1-6.mp4=大别山1-6期顺序。用户需观看核对，若某文件错配告知，我改 `videoUrl` 即可。
- 弹性 IP / HTTPS（P1/P2）未动。

---

## 步骤 18 — 茶文化(r11)接抖音外链 + 外部链接播放改造（2026-08-17）

**用户确认**：视频文件↔标题顺序核对无误（r1–r10 接线保持）；并提供茶文化视频抖音跳转链接。

**改动**：

- `server.js`：r11 `videoUrl` 由 `#` 改为抖音短链 `https://v.douyin.com/3DP2cepSv8M/`（用户贴文含分享文案残片 `03/04 PXM:/ h@b.AT :3pm`，仅取干净 URL）。r11 仍为 `version:'real'`（真人实拍）。
- `public/resources.html`：`play()` 改造——服务器直链（.mp4/.webm/.ogg）仍用 `<video>` 播放；**外部平台链接改为弹窗内"前往平台观看"按钮（新窗口打开）**，不再用 `<iframe>` 内嵌。原因：抖音等有 X-Frame-Options 拦截，iframe 会"拒绝连接"；改按钮后手机端可唤起抖音 App 播放，预览也不会出现死 iframe。
- 同步：`red-platform-public/public/{resources.html,css/style.css}` 已复制；`gallery/db1-6.jpg` 大写后缀已统一小写（步骤17）。
- 重打 `red-platform-update.zip`（24.9MB / 28 条目，不含 videos）：已修复暂存 `public/public` 嵌套问题（rm -rf 旧 public/downloads/gallery 再干净 cp -r），包内无嵌套、顶层 resources.html 含新播放逻辑、server.js 含抖音链接。

**本地校验（4321 重启，删 db.json）**：health OK；r11 title+videoUrl 正确；共 11 条；resources.html/index.html 200；videos/01.mp4、videos/6.mp4 均 200 video/mp4。

**⚠️ 部署（用户先本地预览，后再决定）**：

- 更新包不含视频：服务器上把本地 10 个 mp4 直接丢进 `C:\red-platform\videos\`（静态目录，免重启）或解压后放 `C:\red-platform-update\videos\` 跑脚本。
- 其余同前：传包→解压 `C:\red-platform-update`→管理员 PowerShell 跑 `update.ps1`（同步 server.js/public/downloads/gallery、删 db.json、重启）。
- 弹性 IP / HTTPS（P1/P2）仍待排期。

---

## 步骤 19 — 茶文化(r11)卡片文案与展示微调（2026-08-18）

**用户要求**：

1. 茶文化渐变色块中间文字改为「茶文化」（去掉「· 真人实拍 ·」）。
2. 去掉「真人实拍」字样。
3. 红色标题改为「信阳毛尖：一部流淌在淮河之畔的绿色史诗」。
4. 底部小字改为「讲述一场跨越千年的山水对话与匠心修行」。

**改动**：

- `server.js`：r11 `title` 改为`信阳毛尖：一部流淌在淮河之畔的绿色史诗`、`desc` 改为`讲述一场跨越千年的山水对话与匠心修行。`；`version:'real'` 保留（数据层，仅不再展示）。
- `public/resources.html`：
  - 封面渲染：无 `series` 时只显示 `CAT[r.category]`（即「茶文化」），不再拼接 `· 真人实拍 ·`。
  - 徽章：版本徽章改为仅 `version==='ai'` 时显示「AI数字人」；`real` 不显示徽章，故「真人实拍」字样从封面与徽章彻底移除。
- 同步：`red-platform-public/public/resources.html` 已复制。
- 重打 `red-platform-update.zip`（24.9MB / 28 条目，不含 videos，无嵌套）。

**本地校验（4321 重启，删 db.json）**：health OK；r11 title/desc 正确；resources.html 含新徽章条件（`r.version === 'ai'`）；其余 11 条不变。

**部署**：同步骤 18（传包→解压→跑 update.ps1；视频单独拷）。

---

## 步骤 19 — 模块合并：三省交流 → 全国红色作品联展（2026-08-18）

**用户决策**：去掉"三省联动"环节，将原"作品征集(模块二)"与"三省交流(模块三)"合并为"全国红色作品联展"，含点赞 + 精选留言，弱化地域（去掉鄂豫皖三省限制，改为自由地区字段）；保留独立投稿页 submit.html。

**改动文件**：

- `server.js`：
  - 数据模型：`submissions` 增加 `region`(自由地区)、`likes`(点赞数)、`comments:[{author,content,createdAt,featured}]`；删除 `posts` 集合与原 3 条省份帖，迁移为 4 条 `approved` 作品（含 s2 一条 `featured` 精选留言示例）。
  - 删除 `/api/posts` 两个接口（province 限制已废）。
  - `POST /api/submissions`：新增 `region`，默认 `likes:0, comments:[]`。
  - `GET /api/submissions`：新增 `region` 筛选 + 按时间倒序；**公开端仅返回 `featured` 精选留言**（未成年人内容安全：未精选不外露）。
  - 新增 `POST /api/submissions/:id/like`（免登录计数）、`POST /api/submissions/:id/comments`（留言默认 featured:false）、`GET /api/admin/comments`、`POST /api/admin/comments/:id/feature`（管理员精选/取消）。
- `public/exchange.html`：就地改造为"全国红色作品联展"墙（网格展示已通过作品+类型/地区标签+点赞按钮+精选留言+留言框+我要投稿 CTA）。
- `public/submit.html`：新增"所在地区（省/市）"字段；公告/导航/页脚去掉"鄂豫皖三地"，展示卡加 `region-tag`。
- `public/index.html`：导航"三省交流"→"作品联展"；hero 统计"全国·中小学生红色作品联展"；模块3卡片改"全国红色作品联展"；页脚同步。
- `public/admin.html`：导航/公告/页脚同步；新增"留言精选"标签页 + 面板（拉取全部留言、一键设为精选/取消精选）。
- `public/css/style.css`：新增 `region-tag / wall-grid / work / like-btn / comments / comment / comment-form` 样式。

**校验（本地 4321，删 db.json 重启）**：

- health OK；`GET /api/submissions?status=approved` → 4 条；公开评论仅 featured（s2=1，其余 0）。
- `POST .../s1/like` → likes+1；`POST .../s1/comments` 返回 ok，复查公开评论仍为 0（安全模型生效）。
- `GET /api/posts` → 404（已移除）。页面 index/exchange/submit/admin/resources 均 200；index 已无"三省"字样。

**⚠️ 部署**：改了 `server.js` 数据结构 → 上线必须**删 `C:\red-platform\data\db.json` 再重启**（否则 lowdb 不覆盖旧数据）；前端走 `red-platform-update.zip`（24.9MB / 28 条目，不含 videos）覆盖 `public/`；视频仍单独拷 `C:\red-platform\videos\`。

**待确认/待补**：

- 原 3 条省份示例帖已转为通用"已通过"作品（region 标 湖北·红安/河南·新县/安徽·金寨），如需改文案或地区标签告知。
- 点赞为免登录简单计数（小站够用），如需防刷可加 IP 去重。
- 弹性 IP / HTTPS（P1/P2）仍待排期。

---

## 步骤 20 — 修复作品联展标签对齐（2026-08-18）

**问题**：用户截图反馈 `exchange.html` 中作品卡片顶部的类型标签（如"长征作文"）与地区标签（如"湖北·红安"）不在同一水平线上。

**根因**：`public/css/style.css` 中 `.badge` 设置了 `margin: 6px 6px 0 0`，而 `.region-tag` 没有顶部 margin，两者顶部相差 6px。

**修复**：

- `.work-head` 的 `gap` 由 `0` 改为 `8px`，让标签之间有固定间距。
- 新增 `.work-head .badge { margin: 0; }` 与 `.work-head .region-tag { margin: 0; }`，在作品卡片头部覆盖全局 badge margin，使两个标签顶部对齐。

**验证**：本地 `http://localhost:4321/exchange.html` 已打开预览，待用户确认。CSS 静态文件修改无需重启 Node 服务，刷新即可生效；如之前已打开页面需清缓存刷新。

**涉及文件**：`public/css/style.css`。

---

## 步骤 21 — 全站清除"三省交流"残留（2026-08-18）

**问题**：用户点开 `cpp.html` 后发现导航、正文、页脚仍有"三省交流/三省云端交流/三省交流平台"字样，且全站所有相关三省交流内容未同步改为"全国作品联展"。

**排查**：全仓库 `三省` 命中集中在 `public/cpp.html`（3处）、`public/resources.html`（2处）、`README.md`、`package.json`、`素材清单.md`（历史/配置，`deploy-log.md` 与 `server.js` 合并注释保留）。

**改动**：

- `public/cpp.html`：导航"三省交流"→"作品联展"；正文"三省交流平台"→"全国作品联展"；页脚"三省云端交流"→"全国作品联展"；顺手把指向 exchange 的"发布研学感悟"→"看作品联展"（与 resources 页脚措辞一致，因发帖功能已移除）。
- `public/resources.html`：导航"三省交流"→"作品联展"；页脚"三省云端交流"→"全国作品联展"；"发布研学感悟"→"看作品联展"。
- `README.md`：模块三改"全国红色作品联展"；数据说明"交流发帖"→"联展留言"；接口一览补 like/comments 并移除已删除的 `/api/posts` 两行。
- `package.json`：description 中"三省交流"→"全国作品联展"。
- `素材清单.md`：模块③"三省交流"→"全国作品联展"；两处并列描述同步。

**校验（4321 静态服务）**：`public/` 全目录 grep `三省` = 0 命中；cpp.html / resources.html 已打开预览。CSS/HTML 修改无需重启 Node，刷新即可。

**部署**：前端走 `red-platform-update.zip` 覆盖 `public/`；步骤 21 仅改页面文案、未动 server.js，故单就步骤 21 不必删 db.json。但全仓库 server.js 已含步骤 19 结构（region/likes/comments、无 posts），整体上线必须由 update.ps1 删 db.json 重建。

---

## 步骤 22 — 打包完成与上线步骤（2026-08-18 00:45）

**打包结果**：重打 `red-platform-update.zip` = **23.73 MB / 28 条目**。

- 含：`server.js`（步骤 19 结构，含 `/api/health`）、`update.ps1`、最新 `public/`（步骤 20 标签对齐 + 步骤 21 三省清除）、`downloads/`、`gallery/`。
- 不含 `videos/`（0 条目，390MB 单独拷，避免打包过大/中断）。
- 本地 `/api/health` 校验 OK（`{"ok":true}`）。
- 包位置：`D:\MiMo\Code\WorkWeb\red-platform-update.zip`

**服务器上线（用户在 RDP 管理员会话执行）**：

1. **取包**：把 `red-platform-update.zip` 与本地 `videos/` 文件夹传到服务器。RDP 登录后本机磁盘会映射进远程会话，直接拖拽即可；或用 WinSCP / 阿里云 OSS 中转。
2. **解压**：在服务器解压 `red-platform-update.zip` → `C:\red-platform-update`（得到 server.js / update.ps1 / public / downloads / gallery）。
3. **拷视频**：若服务器 `C:\red-platform\videos\` 还缺这 10 个文件（`01.mp4,02.mp4,03.mp4,04.mp4,1.mp4~6.mp4`），把本地 `videos/` 整个复制到 `C:\red-platform\videos\`（覆盖同名即可）。
4. **跑脚本**：以管理员身份打开 PowerShell，执行：
   ```
   cd C:\red-platform-update
   powershell -ExecutionPolicy Bypass -File .\update.ps1
   ```
   脚本自动：停 `RedPlatform` 服务 → 同步 server.js/public/downloads/gallery → **删旧 db.json 重建** → 启服务 → 健康检查（localhost:80/api/health 200）。
5. **看结果**：脚本末尾显示「健康检查 OK」即成功；失败查 `C:\red-platform\logs\service.log`，或手动 `Restart-Service RedPlatform -Force`。

**上线验证（浏览器，公网）**：访问 <http://47.98.62.190> ；重点核对：

- `cpp.html` 导航/正文/页脚已无「三省交流」字样；
- 作品联展卡片「类型标签」与「地区标签」水平对齐；
- 资源库点开任意视频可正常播放。

**⚠️ 风险提示**：

- update.ps1 会删除 `C:\red-platform\data\db.json` 强制重建，**清空服务器上已有投稿作品**（恢复为初始示例数据）。若需保留历史投稿，先备份该 db.json 再手动迁移。本次 server.js 数据结构已变（新增 region/likes/comments、删除 posts 集合），不删 db.json 会导致旧数据字段缺失、联展页异常，故删除必须执行。
- 弹性公网 IP / HTTPS（P1/P2）仍未处理，当前以 <http://47.98.62.190> 访问；非弹性 IP 若重启/释放会变动，已生成二维码将失效。
- `admin.html` 后台登录保护已加（密码 86829114），但未做 IP/来源限制。

---

## 步骤 23 — update.ps1 一键更新脚本详解（2026-08-20）

> 用户问：`red-platform-update-staging\update.ps1` 这个 `.ps1` 后缀的文件是干什么的？本节把它的用途、执行流程、关键设计点一次性写清。

### 1. 这个文件是干嘛的

`update.ps1` 是**红色教育平台的一键更新脚本**，专用于在阿里云服务器（Windows）上，把你打包好的新版本覆盖到线上运行目录并重启服务。

**用法**：把 `red-platform-update.zip` 解压到服务器 `C:\red-platform-update` 后，在这个文件夹里**以管理员身份运行 PowerShell**，执行：

```powershell
cd C:\red-platform-update
powershell -ExecutionPolicy Bypass -File .\update.ps1
```

脚本自动完成"停服务 → 覆盖新文件 → 清数据重建 → 启服务 → 健康检查"，看到 **`Health check OK`** 即上线成功。不需要手动停服务、拷文件、重启。

### 2. 脚本执行流程（按源码顺序）

| 阶段             | 动作                                                                       | 说明                                                |
| -------------- | ------------------------------------------------------------------------ | ------------------------------------------------- |
| 1. 停服务         | 先 `nssm stop RedPlatform`，再 `Stop-Service` 兜底，等待 2 秒                     | 避免文件被占用导致拷贝失败                                     |
| 2. 拷 server.js | `Copy-Item server.js → C:\red-platform\server.js -Force`                 | 后端主文件强制覆盖                                         |
| 3. 同步文件夹       | `robocopy public / downloads / gallery → C:\red-platform\对应目录`（`/E /IS`） | 整目录覆盖；`/IS` 强制覆盖同名且内容相同文件                         |
| 4. 清数据重建       | 删除 `C:\red-platform\data\db.json`                                        | 强制 lowdb 用最新 `defaults()` 重建（**会重置投稿/留言为初始示例数据**） |
| 5. 启服务         | `nssm start RedPlatform`，再 `Start-Service` 兜底，等待 3 秒                     | 重新拉起网站                                            |
| 6. 健康检查        | `Invoke-WebRequest http://localhost/api/health` 重试 5 次                   | 返回 200 即 `Health check OK`；全失败给出日志路径              |

### 3. 关键设计点（均为历史踩坑的修复）

- **纯英文 / ASCII 注释**：早期中文注释被服务器 GBK 编码误读导致乱码闪退，故整份脚本重写为英文，并仅在必要处保留纯 ASCII，规避编码问题。
- **nssm 用完整路径** `C:\red-platform\nssm.exe`：早期因 nssm 不在 PATH 而报"找不到命令"，改用绝对路径解决（见步骤 7/8 的 nssm 坑）。
- **`robocopy /IS`**：强制覆盖内容相同的文件——早期 robocopy 默认不覆盖同名文件，导致解压后的新 `public` 同步不上去、界面"没变"，加 `/IS` 后问题解决（见步骤 9 上线"界面未变"的修复）。
- **`$Source = $PSScriptRoot`**：脚本以自身所在目录为源，因此必须**和 server.js / public / downloads / gallery 放在同一解压目录**（即 `C:\red-platform-update`）才能正确同步。

### 4. 注意事项

- **会清空数据**：步骤 4 删除 `db.json`，线上已有投稿作品会被重置为初始示例。若需保留历史投稿，先备份该文件再手动迁移；或临时注释掉脚本中 `Remove-Item "$InstallDir\data\db.json"` 那一行再跑。
- **运行目录不可删**：脚本源在 `C:\red-platform-update`（暂存），实际服务跑在 `C:\red-platform`（运行目录）。`C:\red-platform` 是线上服务根，**切勿删除**；`C:\red-platform-update` 跑完可留作备份或清理。
- **需管理员权限**：必须以"管理员身份运行 PowerShell"再调脚本，否则停/启服务会因权限不足失败。

---

## 步骤 24 — node_modules 文件夹作用详解（2026-08-20）

> 用户问：`node_modules` 文件夹是干什么的？本节讲清它的角色、本项目里装了什么、为什么部署时必须带上它。

### 1. 它是干什么的

`node_modules` 是 **Node.js 项目的"本地依赖仓库"**。当你执行 `npm install`（或 `npm install express` 等）时，npm 会把这个项目 `package.json` 里声明的**第三方包及其所有间接依赖**，全部下载并解压到项目根目录下的 `node_modules/` 文件夹里。

- 它不是你写的源码，而是**别人写好的、可复用的代码库**（框架、工具函数等）。
- 项目真正运行时，`server.js` 里的 `require('express')` 之类的语句，就是去 `node_modules/` 里找对应包来加载。
- 类比：相当于 Python 的 `site-packages/`、或前端构建的 `vendor/`——一个集中的"零件仓库"。

### 2. 本项目里装了什么

本项目后端（`server.js`）依赖极简，仅 4 个第三方包 + Node 内置模块：

| 包名        | 作用                                                                        |
| --------- | ------------------------------------------------------------------------- |
| `express` | Web 框架，提供路由、静态文件服务（处理 `/`、`/api/*`、`/downloads`、`/videos`、`/gallery` 等请求） |
| `lowdb`   | 轻量 JSON 数据库，读写 `data/db.json` 存储投稿/留言/资源等                                 |
| `multer`  | 处理文件上传（如投稿图片等 `multipart/form-data`）                                      |
| `qrcode`  | 生成二维码图片（资源页"手机扫码看视频"功能）                                                   |

> `path` / `fs` / `crypto` 是 **Node 内置模块**，随 Node 运行时自带，不占 `node_modules`，无需安装。

`node_modules/` 实际体积远不止这 4 个包——每个包还会带自己的依赖（例如 `express` 内部依赖 `body-parser`、`send`、`serve-static` 等十几个子包），这些"传递依赖"也一起装在里面，所以文件夹看起来文件很多、很大，是正常的。

### 3. 为什么部署时必须带上它

- **服务器靠它才能跑**：NSSM 启动的 `node C:\red-platform\server.js` 一启动就会 `require` 上述包。若 `C:\red-platform\node_modules` 缺失，服务会因"找不到模块"直接崩溃，网站打不开。
- **离线部署**：阿里云服务器上不一定能联网或联网慢，因此部署包（`red-platform-deploy.zip`）里**预先打包了一份离线 node_modules**（约 9.8 MB），解压即用、无需现场 `npm install`。`deploy.ps1` 仅在检测到缺失时才尝试联网安装兜底。
- **更新包不含它**：后续的 `red-platform-update.zip` 只更新 `server.js / public / downloads / gallery`，**不包含 node_modules**——因为依赖没变，服务器上已有的那一份继续用即可，避免每次更新都重新传几百 MB。

### 4. 使用与维护注意

- **运行目录里别删**：`C:\red-platform\node_modules` 是线上服务命脉，删除 = 网站挂掉。需要重装时，在服务器该目录下 `npm install` 即可（需联网）。
- **不进版本库**：`.gitignore` 已把它排除（`node_modules/`），**不要提交到 GitHub**——它体积大、且 `npm install` 能据 `package.json` 精确重建，提交纯属浪费。别人拉取项目后跑一次 `npm install` 即可还原。
- **不用手改**：里面对应的是第三方库的发布版本，手动改很容易改坏；要升级依赖就走 `npm update` / `npm install <包>@版本`。
- **重装判定**：`deploy.ps1` 逻辑是"缺才装"——只有 `node_modules` 不存在时才联网 `npm install`；存在则跳过，节省部署时间。

### 5. 一句话总结

`node_modules` = 项目运行所需的"零件仓库"。本平台靠它加载 express/lowdb/multer/qrcode 四个核心包；首次部署已离线打包进去，线上更新不必重复传，且坚决不要删、不要提交 Git。

---

## 步骤 25 — C++ 程序为什么必须用 Release 而非 Debug（运行库依赖，2026-08-20）

> 用户确认：C++ 闯关程序（步骤 11 的 `三下乡.cpp` / `长征党史闯关.exe`）打分发版要用 **Release**，不能用 Debug——Debug 版在别的电脑上可能缺运行库跑不起来。本节解释根因，并关联到步骤 11 的 `/MT` 静态链接建议。

### 1. Debug 与 Release 到底差在哪（运行库视角）

用 MSVC（Visual Studio / 易语言之外的标准 C++ 编译器）编译时，有 **Debug** 和 **Release** 两种标准配置。两者最关键的区别之一，是**链接了不同版本的 C/C++ 运行库（CRT，C Runtime）**：

| 配置          | 链接的运行库           | 典型 DLL 文件名                                          | 谁机器上有                                                         |
| ----------- | ---------------- | --------------------------------------------------- | ------------------------------------------------------------- |
| **Debug**   | 调试版运行库（带 `D` 后缀） | `MSVCP140D.dll`、`VCRUNTIME140D.dll`、`UCRTBASED.dll` | **仅装了 Visual Studio 的开发机**                                    |
| **Release** | 发布版运行库（无 `D`）    | `MSVCP140.dll`、`VCRUNTIME140.dll`                   | 装了 **Visual C++ 可再发行组件（Redistributable）** 的机器（大多数 Windows 都有） |

文件名里的 **`D` = Debug**。Debug 构建在编译时把"我要用 `MSVCP140D.dll`"这条依赖写死进了 exe 的导入表。

### 2. 为什么 Debug 版在别的电脑上跑不起来

- **Microsoft 规定：调试版运行库（带 D 的 DLL）只随 Visual Studio 一起安装，绝不通过"Visual C++ 可再发行组件包"向普通用户分发。** 这是刻意的——调试运行库含未优化代码、断言检查、内部符号，不适合也不允许流向最终用户。
- 于是，你把 Debug 的 `.exe` 拷到一台**只装了系统、没装 VS** 的电脑（比如学校机房、同事笔记本），Windows 启动时按导入表去找 `MSVCP140D.dll`，**找不到** → 直接弹窗报错：
  > "由于找不到 MSVCP140D.dll，无法继续执行代码。重新安装程序可能会解决此问题。"
- 普通用户没有这个 DLL，也拿不到（它不在可再发行包里），所以"重装程序"也救不了——除非那台电脑也装了整套 Visual Studio，这显然不现实。

### 3. 为什么 Release 版通常能跑

- Release 版依赖的是**不带 D 的运行库**（`MSVCP140.dll` 等），这套**包含在"Visual C++ 可再发行组件 (2015–2022)"里**，而该组件大多数 Windows 机器已预装（很多软件都依赖它），或用户可一键安装。
- 所以 Release exe 在绝大多数目标电脑上能直接双击运行。

### 4. 更稳的做法：`/MT` 静态链接（步骤 11 已推荐）

Release 仍可能遇到"目标机恰好没装 VC++ 可再发行组件"的小概率情况。彻底规避的办法是**静态链接运行库**：

- 编译时加 `/MT`（或 IDE 里把"运行库"设为**多线程 (/MT)**，而非默认的 `/MD` 动态链接）。
- `/MT` 会把运行库**直接打包进 exe 内部**，生成物**不再依赖任何外部 `MSVCP*.dll`**——既不需要 VS，也不需要可再发行组件，拷到任何 Windows（Win7/10/11，64 位）都能跑。
- 代价：exe 体积略增（运行库代码嵌进去了），但对这种几十~几百 KB 的小游戏可忽略。
- 这正是步骤 11 路线 A 规划 `/MT`、并建议路线 B（用户本地编译）"设为静态链接运行库 MT 更佳"的原因。

### 5. Debug 版不适合发布的其它理由（顺带一提）

- **体积大、速度慢**：Debug 不优化、带调试符号与断言，运行明显慢于 Release。
- **行为可能不同**：Debug 会把未初始化内存填成特定模式（如 `0xCC`/`0xCD`）以便排查，而 Release 不填——有些"release 下偶发崩溃 / debug 下正常"或反过来的 bug，根源就在这种差异，所以用 Debug 发给用户反而可能掩盖或引入问题。
- **含调试信息**：泄露源码结构，无必要。

### 6. 落到本项目（C++ 闯关程序）

- 步骤 11 路线 B 由用户本地编译：务必选 **Release + x64**，并**把运行库设为 `/MT`（静态）**，得到不依赖外部 DLL 的 `长征党史闯关.exe`，再发我打包进 `cpp-longmarch-win.zip`。
- 切勿用 Debug 配置发出去——机房/师生电脑普遍无 VS，必然因缺 `MSVCP140D.dll` 打不开。
- 若日后在本助手环境用路线 A 编译，同样要 `/MT`（步骤 11 §3 已规划），且注意 EasyX 的 x64 库名与中文 GBK 渲染（见步骤 11 §3 编码风险）。

**一句话**：Debug 链接"只在开发机存在的调试运行库"，所以换台没装 VS 的电脑就因缺 `MSVCP140D.dll` 起不来；Release 链接"大多数电脑都有的发布运行库"，而 `/MT` 静态链接干脆把运行库嵌进 exe，最稳，最适合分发到机房。

---

## 步骤 26 — 项目制作全过程复盘 + 代码体量评估（2026-08-29）

> 用户提问：整个项目从头到尾的制作过程是怎样的？当前涉及多少行代码？按传统业务开发逻辑，体量如何？本节用实测数据 + 阶段叙事回答，供后续交接与立项参考。

### 1. 代码行数实测（排除依赖/资源/数据）

| 部分         | 文件                                                            | 行数           |
| ---------- | ------------------------------------------------------------- | ------------ |
| 后端         | `server.js`（Express + lowdb + multer + qrcode）                | **261**      |
| 前端页面       | 6 个 HTML（index / cpp / resources / exchange / submit / admin） | **1013**     |
| 前端样式       | `public/css/style.css`                                        | **472**      |
| 前端脚本       | `public/js/reveal.js`（滚动动效，纯原生）                               | **68**       |
| **应用代码合计** | 不含依赖 / 资源 / 数据                                                | **≈ 1814 行** |

**体积都在哪（对照）**：

- `node_modules` 第三方依赖 = **2188 个文件 / 1486 个 js / 10 MB**，**不计入项目代码**（`npm install` 产物，见步骤 24）。
- 整个 `red-platform` 目录显示约 **2070 个文件**，其中约 **72% 是 `node_modules`**。→ **真正手写的就 1800 行出头**，仓库体积与代码工作量是两回事。

### 2. 制作全过程复盘（按阶段）

| 阶段          | 对应步骤     | 关键产出                                                                                           |
| ----------- | -------- | ---------------------------------------------------------------------------------------------- |
| ① 立项与部署方案   | 步骤 0–4   | 助手连不上服务器（安全组只放行用户 IP）→ 改为"一键部署包"方案；安全组开 80、转 EIP 指导                                            |
| ② 首次部署踩坑    | 步骤 5–8   | 文件传输（RDP 映射 / Workbench 助手）；`deploy.ps1` 闪退、nssm 空值、`Can't open service!` 三个 Windows 部署坑逐个修掉   |
| ③ 安全加固      | 步骤 9     | `admin.html` 加密码登录 + Bearer Token 鉴权，审核接口与待审数据收口                                               |
| ④ 常驻与开机自启   | 步骤 10    | NSSM 注册 `RedPlatform` 服务，开机自动拉起                                                                |
| ⑤ 内容与资源建设   | 步骤 11–12 | C++ 闯关程序封装为可分发 exe；党史题库 docx；课堂教程 PDF                                                          |
| ⑥ 资源库与主题演进  | 步骤 13–18 | 视频弹窗播放器 → 茶文化改版 → 视频/图库双大类 + 二维码域名自适应 → 主题整改（重走长征路 / 大别山往事，共 11 条视频）→ 大别山真实文案与视频接线 → 茶文化抖音外链改造 |
| ⑦ 结构整合      | 步骤 19–21 | "三省交流"合并为"全国红色作品联展"（点赞 + 精选留言）→ 标签对齐修复 → 全站清除"三省"残留                                            |
| ⑧ 打包上线与文档沉淀 | 步骤 22–25 | 全量更新包 + `update.ps1`；补录 update.ps1、node_modules、Debug/Release 三篇原理说明                           |

### 3. 体量评估（对照传统业务开发）

**结论：轻量级全栈单体 / 单兵 MVP（原型级），但功能密度高。**

| 参照物                                         | 典型体量                  |
| ------------------------------------------- | --------------------- |
| 传统企业级业务系统（Spring Boot + Vue + MySQL + 独立后台） | **5 万–50 万+ 行**，需团队协作 |
| 一个标准业务模块（单表增删改查 + 列表 + 接口 + 库表）             | **约 1000–5000 行**     |
| **本项目**                                     | **≈ 1814 行手写代码**      |

- 本项目 1814 行覆盖：多页内容站 + 用户投稿/点赞/留言审核 + 带鉴权的管理后台 + 资源库（视频/图库/二维码）+ 文件下载 + 可分发原生 C++ 程序。
- **"小代码、多功能"的原因**：技术栈极简——**零前端框架、零构建步骤**，仅用 `express/lowdb/multer/qrcode` 四个小库，连数据库都用 JSON 文件（lowdb）省掉整整一层。
- 若用"传统业务开发"等价实现（Java/Spring + 前端框架 + 关系库 + 独立后台 + 对象存储），体量至少翻 **5–10 倍（1 万–2 万+ 行）**，且需前后端 + 运维 2–3 人。

**一句话**：体量小（≈1800 行、单仓库、单人可维护），但"前端 + 后端 + 鉴权 + 数据库 + 文件服务 + 部署运维 + 原生程序分发"全链路都有，是**完整可上线的产品，不是 Demo**。

---

## 步骤 27 — 修改流程顺序复盘与正确做法（2026-08-29）

> 用户提问：整个对话中，对项目各部分进行修改的**流程顺序**是否符合正常业务开发逻辑？各问题的正确做法是什么？本节做流程审计，供同类项目复用。

### 1. 总体判定

该项目走的&#x662F;**「目标驱动、边做边改、直接上生产」的原型式迭代**。

- **优点**：上线极快、能跑、文档齐全（本 deploy-log 25+ 步即现成 runbook）。
- **问题**：缺了四个正规环节——**需求/结构冻结、环境分层（dev/staging/prod）、安全前置、变更批次化**。后果是反复全量重部署 + 多次清 `db.json`。

### 2. 实际顺序 vs 规范顺序（核心对照）

| 维度      | 实际发生顺序                                 | 规范业务开发顺序                    |
| ------- | -------------------------------------- | --------------------------- |
| 需求/信息架构 | 边做边定，上线后仍在改模块划分与文案（步骤 19 合并、步骤 21 清残留） | 先定需求、站点地图、命名规范，**冻结后再开发**   |
| 安全      | 公网暴露后（步骤 2–8）才加 admin 鉴权（步骤 9）         | 鉴权/访问控制 **Day-1**，暴露前必做     |
| 环境      | 只有一台生产服务器，改动直推 prod                    | **dev → staging → prod** 分层 |
| 数据      | 结构变了就删 `db.json` 重置                    | schema 版本化 / 迁移，数据不随发版清     |
| 发布      | 小修分散成多轮全量部署                            | 改动批次化 + 本地/预发验证后**单次发布**    |
| 资产      | 视频 / C++ / PDF 随 web 包走                | 大资产与独立产物走 **CDN / 独立发布**    |
| 版本控制    | 大量改动后才 git init                        | **项目第一天就 git init**，增量提交    |

### 3. 各问题点的正确做法

**① 模块合并（步骤 19）后又单独修对齐（20）、清残留（21）**

- 当时：结构合并、标签对齐、全站改名分了三轮部署。
- 正确：**合并模块时一并做全站 `grep` 重命名 + UI 对齐自查**，本地预览通过后单次发布。改名尤其要一次性扫净（`cpp.html` / `resources.html` / 文档都曾漏"三省"）。

**② admin 鉴权滞后于首次公网暴露**

- 当时：`admin.html` 先裸奔公网，后才加 token。
- 正确：任何管理面在暴露前必须有权限控制；上线 checklist 含"默认拒绝 + 鉴权就位"。这是 **P0**，不该等上线后补。

**③ 反复删 `db.json` 重置（步骤 16 / 17 / 19 / 22）**

- 当时：lowdb 文件库，结构一变就删库重建，生产投稿数据被清空。
- 正确：**代码与数据分离**；上线前定稳 schema，之后结构变更用迁移（字段兼容 / 默认值），绝不随发版清生产数据。若用真实 DB（SQLite / PG）这点更突出。

**④ 部署脚本问题在生产才暴露（update.ps1 乱码、界面未变）**

- 当时：编码乱码、robocopy 不覆盖，都是服务器跑时才炸。
- 正确：部署脚本纳入 git 并在 **staging 跑通**；`robocopy` 默认 `/IS` 或先清后同步；部署后自动 smoke test（比对版本号 / 首屏文案），避免"界面没变"才发现。

**⑤ 04.mp4 超 Workbench 10MB 上传限制**

- 当时：到上传时才发现限制，被迫切分卷。
- 正确：大资产在**规划阶段**就走 OSS / 分卷 / 断点续传，不该卡在工具上限才补救。

**⑥ 视频本地托管 + C++ / PDF 混进 web 更新包**

- 当时：视频 390MB 拆出 zip，exe 与 PDF 当 web 包一部分。
- 正确：**视频/大文件上 OSS/CDN**（本文档多处已记为待办，省流量与打包）；原生程序、生成文档是**独立发布物**，单独版本与构建，Web 包只含代码。

**⑦ git 起步晚**

- 当时：对话中段才 init。
- 正确：项目第一天就 `git init` + 增量提交，便于回滚与审计。

### 4. 公允评价（哪些不是"错"）

- **早部署 + `update.ps1` 迭代是务实妥协**：因助手环境连不上服务器、只能由用户 RDP 手动跑，没有 CI/CD 条件，"早上线 + 一键更新"替代了 staging 循环，逻辑自洽——**但它替代不了真正的预发环境**。
- **用户判断到位**：主动要求 admin 保护、指出 Debug/Release 运行库坑、追问 node_modules 作用——都是正经工程习惯。
- **全程 25+ 步部署日志**：等于一份真实 runbook，很多团队都做不到。

### 5. 若重来，推荐的标准流程

1. 定需求 + 信息架构 + 命名规范（**冻结文案与模块**）
2. `git init`，本地 dev 开发
3. 安全（鉴权）与 schema **一并设计**
4. 大资产走 OSS/CDN；原生程序 / 生成文档**独立发布**
5. 部署脚本版本化，**先 staging 验证**
6. **单次集成发布** + 自动 smoke test
7. 生产仅做配置与监控

## 步骤 28 — 第四期视频更换：Workbench 分卷上传方案（2026-09-01）

**背景**：资源库 r4「第四期：寻访北安茶场」更换新视频。新片参数：130.6 MB / 1 分 55 秒 / 1920×1080 / 平均码率 9.02 Mbps / moov 前置（支持边下边播）。原 04.mp4 为 74 MB。核心障碍：阿里云 Workbench 文件上传**单文件限 10 MB**（见步骤 27 复盘⑤），130.6 MB 是上限的 13 倍。

**方案（用户选定 B1 分卷直传，不转码、不上 OSS）**：

1. 本地 Python 按字节切分为 14 卷：`04.mp4.001 ~ 014`（13 × 9.5 MB + 7.13 MB），每卷低于上限；切分累计字节数与原文件严格一致（136,970,710 B），并记录 MD5 = `bf0d5730f611b459e5b5ea0e88a60a3d`。
2. 生成 `merge-04.cmd`（纯 ASCII + CRLF，沿用 update.ps1 乱码教训），流程：`copy /b` 合并 → 字节数校验 → MD5 校验（certutil）→ `net stop RedPlatform` → 旧视频改名 `04.mp4.old` → 新视频就位 → `net start` → curl 健康检查。**任一校验失败不碰原文件**。
3. 用户 Workbench 上传 14 卷 + 脚本到 `C:/red-platform/videos/`，管理员运行，一次通过。
4. `db.json` 无需改动（文件名不变）；旧视频保留为 `04.mp4.old`，改名即回滚。

**插曲 — 健康检查 HTTP 000 是虚惊**：脚本仅等待 3 秒即探测，Node 尚未完成监听。从外网三重验证确认成功：`/api/health` 返回 `{"ok":true}`；`GET /videos/04.mp4` 返回 200 且 `Content-Length: 136,970,710`（与预期分毫不差）；`Accept-Ranges: bytes`（手机可拖进度条）。

**经验**：
- 大文件过 Workbench 的可靠穷办法：分卷 + 校验值内嵌脚本 + 失败不落盘；治本仍是 OSS。
- 健康检查应使用重试循环（update.ps1 式 5 次重试）而非固定 sleep 3 秒；探测异常时先从外网复核，不要急着回滚。
- 回滚设计：旧文件改名保留，出问题改回文件名即可。

