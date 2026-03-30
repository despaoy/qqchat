# NapCat 配置指南

## 配置 NapCat 连接到 NoneBot2

### 步骤 1：打开 NapCat WebUI

在浏览器中访问 NapCat WebUI：
```
http://127.0.0.1:6099/webui/
```

Token: `2e8dc4b58b38`

### 步骤 2：配置 WebSocket 正向连接

在 NapCat WebUI 中，找到 **配置** 或 **设置** 页面，然后配置以下内容：

#### 方法 1：通过配置文件（推荐）

1. 找到 NapCat 的配置文件目录（通常在 NapCat 安装目录下的 `config` 文件夹）
2. 编辑配置文件（通常是 `onebot11.json` 或类似名称）
3. 添加或修改以下配置：

```json
{
  "ws": {
    "enable": true,
    "urls": [
      "ws://127.0.0.1:8081/onebot/v11/ws"
    ]
  }
}
```

#### 方法 2：通过 WebUI 配置

1. 在 NapCat WebUI 中找到 **OneBot 配置** 或 **WebSocket 配置**
2. 启用 **正向 WebSocket**
3. 添加 WebSocket 地址：
   ```
   ws://127.0.0.1:8081/onebot/v11/ws
   ```

### 步骤 3：重启 NapCat

配置完成后，重启 NapCat 以使配置生效。

### 步骤 4：验证连接

检查 NoneBot2 的日志，应该会看到类似这样的信息：
```
[SUCCESS] nonebot | OneBot V11 | Bot <QQ号> connected
```

## 当前服务状态

| 服务 | 地址 | 状态 |
|------|------|------|
| NoneBot2 | http://127.0.0.1:8081 | ✅ 运行中 |
| NapCat WebUI | http://127.0.0.1:6099/webui/ | ✅ 运行中 |
| WebSocket 端点 | ws://127.0.0.1:8081/onebot/v11/ws | ✅ 可用 |

## 测试

配置完成后，您可以：
1. 在 QQ 群中 @ 机器人发送消息
2. 或者直接给机器人发私聊消息
3. 机器人应该会自动回复

## 故障排查

### 如果 NapCat 无法连接

1. 确认 NoneBot2 正在运行（访问 http://127.0.0.1:8081）
2. 检查 WebSocket 地址是否正确
3. 查看 NapCat 和 NoneBot2 的日志

### 如果机器人不回复

1. 确认 NapCat 已连接到 NoneBot2
2. 检查 FastAPI 后端是否运行（http://localhost:8080/health）
3. 查看 NoneBot2 日志中的错误信息
