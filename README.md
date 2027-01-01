# 食运降临 · 官方餐品

这里制作 136 道餐品：「食运家常」94 道、「饮品与汤」21 道、「西餐、日韩与烘焙」21 道。先核对三包原件，再生成 136 道可独立安装与更新的餐品、市场目录和离线 ZIP。本仓只需要公开制作套件，不需要应用源码、Android SDK、Gradle 或联网。

[餐品目录](art/pack/catalog.json) · [实拍与制作原件](tools/breakfast/README.md) · [手机出厂标准](docs/base-pack.md) · [协作约定](AGENTS.md)

## 从原件做出三包

1. 准备 [sdk.lock.json](sdk.lock.json) 中的原版 ZIP。可把它放在本仓 `sdk/` 目录，或通过下方参数传入。程序先验证文件和版本，再解压到本次构建的临时目录。不要把套件源码复制进本仓。
2. 使用 Python 3.13，按 ZIP 中 `tools/art/requirements-sdk.txt` 安装制作依赖（含 NumPy、Pillow、Numba）。准备 Blender 5.3.1、JDK 17、Kotlin/JVM 编译器与中文楷体。默认用 PATH 中的 `blender`、`java`、`kotlinc` 和 Windows `simkai.ttf`。也可指定 `BLENDER`、`JAVA_HOME`、`KOTLINC`、`SHIYUN_CALLIGRAPHY`；设置 `KOTLIN_HOME` 时优先使用该发行版的 `lib` 目录。
3. 在仓库根目录运行（以下为 PowerShell）：

~~~powershell
New-Item -ItemType Directory -Force build/logs | Out-Null
python -B -u build.py --sdk ./sdk/shiyun-pack-kit-1.1.0.zip *> build/logs/food.log
$code = $LASTEXITCODE
Add-Content build/logs/food.log "EXIT=$code"
Get-Content build/logs/food.log -Tail 12
~~~

只有退出码为 0 才取用 `build/release/`。构建先检查原件、接触关系和真实网格，再压缩、复核画质、写入题字和预览，最后验包。失败保留上一次完整成品。快速核对身份、精选及失败恢复用 `python -B -m unittest test_build test_market`。

## 做一份可订阅的目录

先准备套件里的 `tools/art/requirements.txt`。使用 [market.py](market.py) 读取已经验收的三包，不需要重做模型。[单菜版本](catalog/market.json)控制更新，[主题与精选](catalog/selection.json)控制浏览和首装。餐品身份沿用目录中的 ID。三个整包是制作与离线交接的分组，市场则按 17 个用餐主题浏览。新增主题不占用首装的 16 个位置。

- **生成目录**：运行 `python -B market.py`。输出在 `build/release/market/`，无需配置密钥。目录是 UTF-8 JSON（`format: 2`）。手机按用户确认的 GitHub 仓库或 HTTPS 地址订阅，更换地址或导入离线目录覆盖现有来源时须再次确认。
- **验证一次升级**：在全新的输出位置运行 `python -B exercise_market.py --output build/demo`。正式目录 `market/`（第 4 版）和测试目录 `coffee-update/`（第 5 版）共享相同的餐品 ID 和命名空间。让应用锁定正式目录；在手机导入正式目录的 `shiyun-offline.zip`，安装咖啡后再导入第二份。只有咖啡从 1.0.0 升到 1.0.1，原菜单不用重选。[验收脚本](exercise_market.py)还逐道对比模型、贴图、题字、预览和标签。测试不改写正式配方。
- **维护来源**：只改一盘时，递增该菜版本和目录 `revision`。传入上一批目录 `--previous` 和固定版本的 HTTPS `--base-url`；未改的内容沿用原地址，不能覆盖原附件。脚本仅生成本地文件，不上传。完整约定见解压套件的 `tools/pack/MARKET.md`。

## 交给家人或应用

- **手机**：去餐品市场添加来源，或在来源管理里选 `shiyun-offline.zip`。不用解压。预览后确认，再挑选需要的餐品安装并加入菜单。普通旧版 `.sypack` 仍走「资源包」导入。没网络时已装餐品照常可抽。
- **应用**：市场交付位于 `market/`。应用只锁定市场目录、136 张小图和 16 道精选，不嵌入其余餐品或完整 ZIP。市场不识别或接管旧整包。
- **制作与审片**：出厂对照使用 `base.sypack`、`drinks-soups.sypack`、`western.sypack`、`catalog.json`、`catalog.csv`、`plates.json`、`bowl.json`。独立审片另需 `legacy/`。制作端只传成品与套件，不互相读取源码。
