# 灰机 Wiki 助手

## 这是什么？

灰机 Wiki 的帮助文档有提到[“使用 VS Code 维护代码”](https://www.huijiwiki.com/wiki/%E5%B8%AE%E5%8A%A9:%E7%81%B0%E6%9C%BAWiki%E6%95%B0%E6%8D%AE%E6%9B%B4%E6%96%B0%E5%99%A8%5C%E4%BD%BF%E7%94%A8VS_Code%E7%BB%B4%E6%8A%A4%E4%BB%A3%E7%A0%81)。然而，如果你真的按文档里这么做了，你只会得到 WikiText 的报错：`ErrorName: Error; ErrorMessage: Invalid response from API;`。这是灰机 Wiki 部署的 Cloudflare 验证所致。所有直接对灰机 Wiki 的访问，即使是 api 请求，都会得到 Cloudflare 的验证页面，而不是正确的 api 结果。

这个小脚本可帮助你绕过灰机 Wiki 的 Cloudflare 防护，以搭配 WikiText 插件。它利用 Flaresolverr 跳过 Cloudflare 防护，将正确的 api 结果返回。

## 如何使用？

1. 确保你已经安装并启动了 [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr) 、安装了 [uv](https://docs.astral.sh/uv/) 。
2. 安装依赖：在项目根目录运行 `uv sync` 。
3. 在脚本中设置 `FLARESOLVERR_HOST` 和 `FLARESOLVERR_PORT` 为你 Flaresolverr 的主机名和端口号。
4. 设置 `WIKI_HOST` 为你要编辑的 Wiki 域名，并设置插件配置 `WikiText: Host` 为 `localhost:8000` ，协议为 `http://` 。
5. 启动脚本。现在你可以在 VS Code 中编辑灰机 Wiki 了。
