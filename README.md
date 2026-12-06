# 粤学

粤拼声母韵母 + 九声六调 + 会话词汇，Windows x64。

## 当前版本 1.1.0

下载：[YueXue-1.1.0-setup.exe](https://github.com/lzm-Python/yuexue/releases/download/v1.1.0/YueXue-1.1.0-setup.exe)，79,639,976 字节。

这一版加了自动检查更新：启动 15 秒后静默查一次，之后每 6 小时再查；有新版本弹窗问你，确认后带进度条下载，下完可立即重启装上。查不到更新或网络不通时完全不打扰。

**升到 1.1.0 需要手动装一次**，因为 1.0 没有更新通道。从 1.1 往后的版本都能在程序里自动升级，不用再来仓库手动下。

校验 SHA256：`40B69BCA31510CF92154E71FDC5C8F16D8DBDBE1B2EBFB18969349381E967213`，程序更新时另按 latest.yml 的 sha512 自动校验。

## 历史版本 1.0.0

安装版：[YueXue_1.0.0_setup.exe](https://github.com/lzm-Python/yuexue/releases/download/v1.0.0/YueXue_1.0.0_setup.exe)，79,310,450 字节
便携版：[YueXue_1.0.0_portable.exe](https://github.com/lzm-Python/yuexue/releases/download/v1.0.0/YueXue_1.0.0_portable.exe)，72,024,420 字节
## 源码

完整源码在 `desktop/` 目录下：`main.js` 是主进程，`app/index.html` 是全部界面与数据，`app/audio/` 是 160 条发音音频，`build/icon.ico` 是应用图标，`_build_content.py` 负责生成 index.html，`_verify.py` 校验音频与数据完整性。

本地跑起来：装 Node 后在 `desktop` 下执行 `npm install`，然后 `npm start` 预览，`npm run build` 出安装包。打包会在 `dist/` 生成 `YueXue-<版本>-setup.exe` 与 `latest.yml`，两个都传进对应 Release，程序就能自动发现新版本。

## 许可

本项目采用 MIT 许可，全文见 [LICENSE](LICENSE)。可自由使用、修改、商用与闭源分发，只需保留版权与许可声明；作者不对使用后果承担责任。

第三方组件不适用上述许可：Electron 遵循 MIT，Node.js 运行时遵循 MIT，拼音数据与 160 条发音音频为本项目自有，如有引用外部语料会在提交记录里注明。
