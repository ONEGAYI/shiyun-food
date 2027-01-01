# 蒜蓉烧烤

## 烤茄子

[Isti Dining Table 的带蒂整茄](https://istidiningtable.com/cumin_eggplant/amp/) · [无锡君来洲际的紫皮与剖口](https://touch.travel.qunar.com/comment/10157983499) · [香港小鱼儿的茄肉与焦香蒜蓉](https://www.getreadyhk.com/lifestyle/restaurants/item/2832-little-fish-grill)

- 长茄烤软摊开，靠蒂一端窄、尾端宽。深紫褐色的外皮油亮，边缘有凹凸不一的皱褶。
- 纵剖后两边还连着皮；浅金色茄肉带长纤维，中间凹下去，靠近两头能看到撕开的茄肉。
- 金棕蒜蓉顺着肉沟铺开，有油汁，也有深浅不一的碎粒，撒上绿葱和少量红椒圈。

## 烤生蚝

[珠海枫记烧蚝](https://tw.trip.com/restaurant/china/zhuhai/detail/restaurant-133016524/)（[整盘半壳](https://ak-d.tripcdn.com/images/0105f12000q1kpi1bE8DF_D_750_520_Q90.jpg?proc=autoorient)） · [凤凰网的烤架群照](https://ishare.ifeng.com/c/s/v002GqQ6Wbp6FR--jezRJ0grEW1uGar98y--sjgcPq2z7O4S4__) · [深圳探鱼](https://www.tripadvisor.com.sg/Restaurant_Review-g297415-d15686443-Reviews-Tanyu_Futian_Coco_Park-Shenzhen_Guangdong.html)（[侧面壳片与蒜蓉](https://dynamic-media-cdn.tripadvisor.com/media/photo-o/18/12/2a/69/photo2jpg.jpg?h=1000&s=1&w=1000)）

- 半壳一端收窄，另一端张开；不规则的壳口翻起波浪。外壁是层层翘起的灰褐色薄片，内侧是光滑的珠白弧面。
- 蚝肉饱满，乳黄的肚腹旁有一道卷曲的黑褐裙边，深色蚝汁留在壳窝里。
- 油亮的金黄蒜粒堆在中段，杂着红椒圈和短葱花，蚝肉两头仍然露在外面。

## 压缩后对照

两盘都通过 L3，未退档。下表取两机位中较低的前景 PSNR，体积按模型的 zlib 压缩结果计算。

| 餐品 | 近景（360 × 285） | 入格（168 × 132） | 成品 |
| --- | --- | --- | --- |
| [烤茄子](../garlic_grill.py) | 紫皮从蒂头连到宽尾，皱边内侧露出浅金茄肉。蒜粒、葱花和红椒圈落在纵向凹槽里。 | 浅盘衬出深紫长茄，窄蒂和宽尾仍能分辨，蒜蓉顺着剖口铺成长条。 | 23,594 面，46.02 dB，305.7 KiB |
| [烤生蚝](../garlic_grill.py) | 前排能看清灰褐外壳的层叠薄片、珠白内壁和蚝肉的深色裙边。蒜蓉堆在肉上，两端露出鼓起的肚腹。 | 墨青盘上四只半壳各自分开，波浪形白边围着四小堆金蒜，和茄子上的长条蒜蓉明显不同。 | 28,498 面，47.18 dB，362.5 KiB |
