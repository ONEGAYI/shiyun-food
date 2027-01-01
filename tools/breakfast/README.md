# 官方餐品的手机食器

在[配方表](recipes.py)登记模型，在[餐品目录](../../art/pack/catalog.json)登记稳定 ID、菜名、分类、标签和包归属。先看实拍，再按[出厂标准](../../docs/base-pack.md)建模。[构建入口](../../build.py)使用锁定 SDK 的 Kitchen 和网格工具，以厘米为单位，Z 轴朝上。

- 鲜肉包和水蒸蛋的[几何原件](../../native/DishMesh.kt)由[独立导出器](../../native/WritePlates.java)读取，再由[上桌造型](native_dishes.py)处理面皮、蛋羹与肉末。
- 茶叶蛋使用早市落盘时的[经线和相对摆位](../../art/egg.json)，配合 SDK 青花盘和蛋纹模板，在[手机食器](tray_mesh.py)中拆槽前保持原 UV。这里不再加载整个早市场景。
- 单杯和豆浆油条共用[青花杯配方](soyware.py)，分别生成完整食器。红烧肉饭用[碗与饭菜](../fold/braise.py)、[釉下和肉皮](../../art/fold/05.png)、[切面](../../art/fold/06.png)及[独立食器导出](../fold/tray.py)，无需折夜场景或摄影模块。

选菜参考：[上海早餐](https://english.shanghai.gov.cn/en-GlobalTasteinShanghai2026-LocalFlavors/20260515/83c642503a5049a68673b4d85c677222.html)、[汉味早点](https://www.wuchang.gov.cn/zjwc/wcly/chi/hwzd/202103/t20210324_1655434.html)、[广州早茶](https://sw.gz.gov.cn/swzx/gnmy/content/post_11016191.html)。[肉末蒸水蛋实拍](https://omnivorescookbook.com/steamed-egg-with-minced-pork/)用来观察肉粒、油光和酱汁的边界。

## 新品实拍对照

### 第 4 版市场 · 日常搭配 20 道

各组记录了实拍原页、外形与切面观察，以及压缩后近景和入格图的对照结果。

- **日韩料理**：[寿司、饭团](references/sushi_bar.md)；[石锅拌饭、韩式炒年糕](references/k_table.md)；[日式炸猪排](references/fried_cutlet.md)。
- **凉菜与卤味**：[拍黄瓜、凉拌木耳](references/cold_starters.md)；[夫妻肺片、酱牛肉](references/beef_stall.md)；[卤鸭腿](references/duck_shop.md)。
- **面包与烘焙**：[牛角包、蛋挞](references/flaky_bakes.md)；[吐司、菠萝包](references/soft_bread.md)；[贝果、甜甜圈](references/bread_rings.md)。
- **水果与轻食**：[水果拼盘、燕麦碗](references/fruit_oats.md)；[鸡胸肉沙拉、牛油果沙拉](references/salad_bowls.md)。

### 第 3 版市场 · 周末聚餐 16 道

每道先看实拍，再检查压缩后的近景和入格图。点菜名查看原图来源、辨识点与核对结果。

- **火锅与麻辣烫**：[麻辣烫、冒菜](references/chili_bowls.md)；[麻辣香锅](references/spice_wok.md)；[九宫格火锅](references/copper_pot.md)。
- **串串香与炸串**：[串串香、炸串](references/skewer_stall.md)，一款煮在红汤里，一款炸好装盘。
- **烧烤与夜宵**：[羊肉串、烤鸡翅](references/charcoal_meat.md)；[烤茄子、烤生蚝](references/garlic_grill.md)；[小龙虾](references/river_crayfish.md)。
- **西式正餐**：[牛排、奶油蘑菇汤](references/bistro.md)；[意大利面](references/trattoria.md)；[披萨、焗饭](references/cheese_oven.md)。

### 第 2 版市场 · 新增 23 道

下列各组按菜记录实拍原页、造型依据和压缩后 360 × 285 近景与 168 × 132 入格图的核对结果。

- **家常汤**：[番茄蛋汤、酸辣汤、菌菇豆腐汤](references/soups_red.md)；[冬瓜排骨汤、玉米胡萝卜鸡汤、萝卜牛肉汤](references/soups_clear.md)。
- **盖饭与煲仔饭**：[咖喱鸡排饭、照烧鸡腿饭](references/cutlet_rice.md)；[广式叉烧饭、鳗鱼饭](references/roast_rice.md)；[肥牛饭、腊味煲仔饭](references/sizzling_rice.md)。
- **饺子与锅贴**：[猪肉白菜水饺、牛肉锅贴](references/filled_dumplings.md)。
- **地方粉面**：[兰州牛肉面、重庆小面](references/northern_noodles.md)；[螺蛳粉、桂林米粉](references/guangxi_noodles.md)。
- **饮品与甜点**：[珍珠奶茶、柠檬茶](references/tea_shop.md)；[牛奶、鲜榨橙汁、杨枝甘露](references/fresh_treats.md)。

### 之前的批次

[西餐、饮品与汤的六款新品](THEMES.md)包含汉堡断面、炸衣、冰棱等细节的实拍与双机位核对。

按批次查看午餐的实拍来源、造型与手机成品：[1.3.0 的 11 道主菜和 12 道配菜](LUNCH.md#130--配一桌家常菜)、[1.2.0 的家常菜与主食](LUNCH.md#120--家常菜与主食)。

1.1.0 的咖啡、炸肉饼、烤冷面和肠粉先出了轻模，精修前逐道看过实拍，再改造型。压缩后核对了 360 × 285 近景和 168 × 132 入格图，并在 1080 × 2400 的 Android 模拟器上看了四份同桌的端盘、落定和重抽。

| 配方 | 实拍来源 | 成品核对 |
| --- | --- | --- |
| [咖啡](coffee.py) | [WMF 拉花](https://www.wmf.com/de/de/stories/latte-art.html)、[Double Tall 杯碟](https://tabelog.com/miyagi/A0401/A040105/4007523/dtlphotolst/smp2/) | 矮杯配短耳，奶泡收成郁金香。小图里能看清深色咖啡和白色花心，落盘时拉花与液面不分离。 |
| [炸肉饼](fried_meat_pie.py) | [阿云的整饼与切面](https://ifoodie.tw/post/5f200ac702935e109534aadc)、[高雄美食地图的馅饼近照](https://inmap.tw/archives/71522) | 两半错开摆放，金黄的炸皮上有细泡。切面能看见一圈浅色面瓤包住肉馅。 |
| [烤冷面](kao_leng_mian.py) | [铁板制作与切段](https://www.theworldofchinese.com/2022/01/the-ubiquitous-street-snack-thats-neither-noodle-nor-roll/)、[卷口特写](https://fabulousfusionfood.com/recipes/misc-kao-lengmian-grilled-cold-noodles) | 面片裹蛋卷肠，切成宽窄不同的扁卷。入格后还能认出酱色焦边和露出的肠。 |
| [肠粉](cheung_fun.py) | [Epicurious 鲜虾肠粉](https://www.epicurious.com/recipes/food/views/shrimp-cheung-fun-rice-rolls-nom-wah)、[CiCi Li 的卷口和豉油](https://cicili.tv/shrimp-cheung-fun-recipe/) | 三条薄米皮错开铺在浅碟里，卷口透出虾色。豉油贴着盘底，端盘时没有跟着粉卷滑动。 |

## 回看 V19 的透明食器

在本仓根目录运行 `pwsh -NoProfile -File tools/breakfast/build_feast.ps1 -OutDir ../feast-plates -Offline`，或 `python -B build.py --stills ../feast-plates`。使用同一套离线工具和[固定的 20 份历史食器](check_feast.py)。输出目录必须是新目录。已有早期部件时，可用 `-MeshBuild` 指向含 `exports/breakfast` 和 `generated/shiyun/assets/stage/acting` 的历史构建目录。

- `<slug>.png` 为常规视角，`low/<slug>.png` 为低视角，`tilt1` 至 `tilt5` 为中间视角。每张 640 × 512，RGBA 透明背景，保留食物在器皿上的阴影，不含桌面投影。单品名使用餐单的 slug，另两份为 `tea_egg`、`soy_milk`。
- `bounds.csv` 用同一行对应两端投影。前四个坐标为常规视角，后四个为低视角，单位是原图像素；非零透明度外接矩形包含左、上边界，不含右、下边界。
