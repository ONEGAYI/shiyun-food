# 食运降临 · 官方餐品

这里制作 136 道餐品。手机按 17 个主题浏览，首次启用市场只安装 16 道精选，之后按单菜更新。制作、审片和离线交接使用下列整包。只需公开制作套件即可离线重建，不依赖应用源码、Android SDK 或 Gradle。

[餐品目录](art/pack/catalog.json) · [实拍与制作原件](tools/breakfast/README.md) · [手机出厂标准](docs/base-pack.md) · [协作约定](AGENTS.md)

## 整包怎么分

| 包名 | 文件 | 道数 | 主要内容 |
| --- | --- | ---: | --- |
| 家常菜肴 | `base.sypack` | 44 | 家常肉菜、鱼虾、时蔬、蛋与豆腐、凉菜与卤味 |
| 米面主食 | `staples.sypack` | 26 | 米饭、饭团、粉面、饺子和馄饨 |
| 早餐与轻食 | `breakfast.sypack` | 22 | 早点、小吃、烘焙、水果和沙拉 |
| 外食与聚餐 | `western.sypack` | 25 | 快餐、火锅、烧烤、西餐和日韩料理 |
| 汤饮与甜点 | `drinks-soups.sypack` | 19 | 粥、汤羹、饮品和甜点 |

在[餐品目录](art/pack/catalog.json)的 `packs` 里按交接顺序列出包名短 ID。每道菜的 `pack` 只填其中一项。例如单杯豆浆在 `drinks-soups`，豆浆油条在 `breakfast`。主题不决定归属，换包不换餐品 ID。

新增整包时，在 `packs` 加一个短 ID，在 [manifests](art/pack/manifests) 放同名 JSON（包 ID 为 `@shiyun/<短 ID>`），再分配餐品。撤包时先调走全部餐品，再移除声明和对应清单。调整受影响整包的版本。定稿后同步上表和[本批交付用例](test_market.py)，运行 `python -B -m unittest test_market` 核对包名、数量和代表菜。构建、市场导出和应用交接都按目录读取，无需改脚本里的包名。仅调整整包归属时，请用 `--previous` 确认单菜与预览未变，保持单菜版本和市场目录版本不变。

## 从原件制作整包

1. 准备 [sdk.lock.json](sdk.lock.json) 中的原版 ZIP。可把它放在本仓 `sdk/` 目录，或在构建命令末尾加 `--sdk <ZIP 路径>`。程序先验证文件和版本，再解压到本次构建的临时目录。不要把套件源码复制进本仓。
2. 使用 Python 3.13，按 ZIP 中 `tools/art/requirements-sdk.txt` 安装制作依赖（含 NumPy、Pillow、Numba）。准备 Blender 5.3.1、JDK 17、Kotlin/JVM 编译器与中文楷体。默认用 PATH 中的 `blender`、`java`、`kotlinc` 和 Windows `simkai.ttf`。也可指定 `BLENDER`、`JAVA_HOME`、`KOTLINC`、`SHIYUN_CALLIGRAPHY`；设置 `KOTLIN_HOME` 时优先使用该发行版的 `lib` 目录。
3. 在仓库根目录运行（以下为 PowerShell）：

~~~powershell
New-Item -ItemType Directory -Force build/logs | Out-Null
python -B -u build.py *> build/logs/food.log
$code = $LASTEXITCODE
Add-Content build/logs/food.log "EXIT=$code"
Get-Content build/logs/food.log -Tail 12
~~~

只有退出码为 0 才取用 `build/release/`。构建先检查原件、接触关系和真实网格，再压缩、复核画质、写入题字和预览，最后验包。失败保留上一次完整成品。快速核对原件身份、精选、批次和失败恢复用 `python -B -m unittest test_build test_market`。

## 做一份可订阅的目录

先准备套件里的 `tools/art/requirements.txt`。使用 [market.py](market.py) 按 `build/release/catalog.json` 读取已经验收的整包，不需要重做模型。[单菜版本](catalog/market.json)控制更新，[主题与精选](catalog/selection.json)控制浏览和首装。餐品身份沿用目录中的 ID。新增主题不占用首装的 16 个位置。

- **生成目录**：运行 `python -B market.py`。输出在 `build/release/market/`，无需配置密钥。目录是 UTF-8 JSON（`format: 2`）。手机按用户确认的 GitHub 仓库或 HTTPS 地址订阅，更换地址或导入离线目录覆盖现有来源时须再次确认。
- **验证一次升级**：在全新的输出位置运行 `python -B exercise_market.py --output build/demo`。正式目录 `market/`（第 4 版）和测试目录 `coffee-update/`（第 5 版）共享相同的餐品 ID 和命名空间。让应用锁定正式目录；在手机导入正式目录的 `shiyun-offline.zip`，安装咖啡后再导入第二份。只有咖啡从 1.0.0 升到 1.0.1，原菜单不用重选。[验收脚本](exercise_market.py)还逐道对比模型、贴图、题字、预览和标签。测试不改写正式配方。
- **维护来源**：只改一盘时，递增该菜版本和目录 `revision`。传入上一批目录 `--previous` 和固定版本的 HTTPS `--base-url`；未改的内容沿用原地址，不能覆盖原附件。脚本仅生成本地文件，不上传。完整约定见解压套件的 `tools/pack/MARKET.md`。

## 交给家人或应用

- **手机**：去餐品市场添加来源，或在来源管理里选 `shiyun-offline.zip`。不用解压。预览后确认，再挑选需要的餐品安装并加入菜单。普通旧版 `.sypack` 仍走「资源包」导入。没网络时已装餐品照常可抽。
- **应用**：市场交付位于 `market/`。应用只锁定市场目录、136 张小图和 16 道精选，不嵌入其余餐品或完整 ZIP。市场不识别或接管旧整包。
- **制作与审片**：出厂对照使用 `catalog.json`、其中声明的全部 `.sypack`、`catalog.csv`、`plates.json`、`bowl.json`。独立审片另需 `legacy/`。制作端只传成品与套件，不互相读取源码。
