# Modeling timeline

[Project](../README.md) · [Event log](trajectory.jsonl) · [Run details](README.md)

31 December 2026, UTC. The table follows the original task, progress updates, and visual checkpoints in order of completion. Select an image title to open the exact snapshot. The event column gives the thread and sequence number in the log.

| Time | Event | Checkpoint |
| --- | --- | --- |
| 01:18:15 | main 1 | **Task** · 根据参考图生成3d模型 注意她是鬼 身子反的是正常的 |
| 01:18:19 | main 2 | 我先找出参考图，确认她的头、躯干和四肢分别朝哪边，再用项目里的 Blender 人像建模技能制作模型。会保留你特意说明的反身姿势。 |
| 01:18:27 | main 5 | [Scaled two-view reference](images/main-01.png) · 1168 × 1320 |
| 01:19:35 | hair 3 | [Hair reference crops](images/hair-01.png) · 1392 × 684 |
| 01:19:54 | main 12 | 参考图里，脸和背后的月牙领片朝同一边，红领巾和鞋尖朝另一边。我会按这个关系建模。原图给了正面和侧面，我会用你配置的 GPT Image 技能补两张头部斜视参考，辅助判断脸颊和下巴的形状。 |
| 01:20:02 | main 14 | [Paired head crops](images/main-02.png) · 512 × 255 |
| 01:21:02 | main 23 | [Vertex map for fitting](images/main-03.png) · 1580 × 1250 |
| 01:21:10 | main 24 | [Additional head angles](images/main-04.png) · 1000 × 498 |
| 01:21:50 | main 31 | 两个补充角度已生成。我也核对了 Blender 官方头模的拓扑，接下来会按原图调整眼睑、鼻尖、嘴唇和下颌，再从侧面检查反向颈部与衣领的衔接。 |
| 01:23:20 | uniform 15 | [First garment assembly](images/uniform-01.jpg) · 1880 × 840 |
| 01:23:50 | hair 14 | [First hair montage](images/hair-02.png) · 1116 × 1116 |
| 01:23:51 | legs 15 | [First limb and shoe pass](images/legs-01.png) · 1474 × 750 |
| 01:24:24 | main 40 | [First head renders](images/main-05.jpg) · 1530 × 566 |
| 01:24:33 | main 41 | 第一版头部已经从正面、斜面和侧面渲染过。侧脸轮廓接近原图，眼睛还显得偏圆，肤色也偏亮。我会加上眉睫和短发后再调眼神，同时检查领片、袖口和鞋跟的轮廓。 |
| 01:25:04 | hair 18 | [Hair silhouette comparison](images/hair-03.png) · 1374 × 1020 |
| 01:25:28 | main 47 | [Revised eyes and brows](images/main-06.jpg) · 1530 × 566 |
| 01:25:47 | uniform 26 | [Revised uniform](images/uniform-02.jpg) · 1880 × 840 |
| 01:26:31 | main 53 | [First full assembly](images/main-07.jpg) · 1700 × 892 |
| 01:26:36 | legs 26 | [Shoe and cuff refinements](images/legs-02.png) · 1474 × 750 |
| 01:27:18 | main 57 | 全身初版已拼好。正面能同时看到脸、月牙和鞋跟，侧面也能看清头和身体朝向相反。试渲染发现衣领附近有两处皮肤穿出，鞋面和鞋底之间也有细缝，我会修好后再检查各个角度。 |
| 01:27:44 | legs 31 | [Final limb comparison](images/legs-03.png) · 1474 × 750 |
| 01:28:02 | main 61 | [Head and neck refinement](images/main-08.jpg) · 1530 × 566 |
| 01:28:14 | uniform 38 | [Four-view uniform check](images/uniform-03.jpg) · 1880 × 840 |
| 01:28:14 | legs 33 | 已完成双手、腿、长袜和乐福鞋，保留反身朝向。已复查袖口、裙摆与手指的间距，修复鞋底缝隙。建模脚本为 [limbs.py](work/limbs.py)，手模数据为 [limbs_hand.json](work/limbs_hand.json)。共新增查看 3 张拼图。 |
| 01:28:52 | hair 34 | [Four-view hairstyle check](images/hair-04.png) · 1196 × 1196 |
| 01:29:03 | uniform 43 | 已完成 [制服模型脚本](work/uniform.py) 和 [四视角预览](images/uniform-03.jpg)。月牙方领朝脸部方向，红领巾朝身体正面，保留反身设定。两张参考图的方领下缘高度不同，采用正视图的高度。 |
| 01:29:19 | hair 36 | 发型和双金发夹已完成，主脚本为 [hair.py](work/hair.py)。[四视图](images/hair-04.png) 和 [检查结果](work/hair_qa.json) 已保存。Blender 版有 12,092 根绑定头皮的可编辑发丝，GLB 版使用静态发束。后脑轮廓依据原图两个视角推定。本次新增查看 4 张图片。 |
| 01:29:23 | main 72 | [Revised full assembly](images/main-09.jpg) · 1700 × 892 |
| 01:29:59 | main 75 | 第二轮全身渲染里，领片上的穿帮和鞋底缝隙都已消失。原图正、侧两视图的方领下缘高度不一致，我采用了正视图的高度，保留月牙和双道滚边的位置。接下来会复查领口内侧，并测试可旋转的离线预览。 |
| 01:31:59 | main 82 | [Additional oblique view](images/main-10.png) · 570 × 570 |
| 01:32:21 | main 85 | Blender 工程和 GLB 已导出。我重新打开工程做了几何检查，头颈网格没有自交，也没有再穿过上衣。正在从成品工程渲染正面、侧面、背面和特写，并检查 GLB 里的眼睛颜色和朝向。 |
| 01:33:07 | main 90 | [Full-resolution render checks](images/main-11.jpg) · 1700 × 805 |
| 01:35:24 | main 99 | GLB 重新导入后，脸和鞋尖的朝向相差约 180°，反身设定保留了。检查还发现瞳孔中心有两个极小的零面积三角形，我会重做这部分网格，再复测导出文件。 |
| 01:35:36 | legs 50 | 已完成 GLB 回读核验。新版眼睛顶点色已全部落在有效范围内，朝向与尺寸保持一致。另发现瞳孔中心两处零面积三角形，已把检测加入 [glbcheck.py](work/glbcheck.py)，等待修正后复验。未新增读图。 |
| 01:37:19 | main 107 | [Model presentation](images/main-12.jpg) · 1420 × 1077 |
| 01:37:29 | main 110 | [Viewer and reference comparison](images/main-13.jpg) · 1610 × 1190 |
| 01:38:19 | main 114 | [Viewer after layout changes](images/main-14.jpg) · 1700 × 598 |
| 01:38:51 | main 116 | 修正后的 GLB 已通过回读检查，零面积三角形已清零。离线预览也在断网状态下测过，能旋转、缩放、切换灰模和查看参考对照。我会把模型、预览和渲染图整理在同一个文件夹里。 |
| 01:41:15 | main 123 | 模型已完成，**保留了女鬼头身相反 180° 的设定**，脸与背领月牙朝向同一侧，红领巾和鞋尖朝向另一侧。 [Open the model notes](../说明.md) |

The table shows the first paragraph of each message. The [event log](trajectory.jsonl) preserves the full text with local paths replaced. The [final GLB report](../核对/GLB.json) records the results after the pupil geometry was repaired.
