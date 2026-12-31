# 🦊 羊羽 · AI 游戏开发工具箱

## 第 004 期 ｜ 用 AI 做一棵有手绘感的树

[**下载树木 Skill 和提示词**](https://github.com/beastboy001/YangYu-GameDev-Toolkit/releases/download/ep004-v1.0.0/yangyu-stylized-tree.zip)　·　[**复制提示词**](#prompt)　·　[**安装与使用**](#install)　·　[查看源码](episodes/004/yangyu-stylized-tree)

![Blender 日光实测，绿橡、樱花与秋枫](episodes/004/Day.png)

想让树冠看起来蓬松，可以先试试**球形法线**。把一簇叶子想象成一个球，让叶片的着色法线沿球面向外。这样既能保留树冠边缘的碎叶，又能让亮面连成片。

<a id="prompt"></a>
### 复制给 AI 的完整提示词

把下面整段交给能写 Blender 脚本的 AI 编程助手。若想复现本期模型，推荐使用下方配套脚本。

```text
请在 Blender 中创建一棵具有动画电影手绘质感的风格化 3D 树木。

树木造型
树干自然弯曲，具有不规则的粗细变化和非对称分枝。树冠由多个大小不同、相互重叠的蓬松叶团组成，整体轮廓自然、有层次。

树叶与法线
使用带有手绘笔触的叶片，通过球形法线（Spherical Normals）处理每簇树叶的受光方向，使树冠形成统一、柔和的大面积明暗关系。

材质与色彩
使用三阶卡通着色（Toon Shading），亮部偏黄绿，中间色为自然草绿，暗部偏蓝绿色。加入细腻的水彩笔触和适量色彩变化。

光照效果
加入树叶透光（Translucency）、逆光轮廓（Rim Lighting）和柔和的环境遮蔽。阳光从背后照射时，树冠边缘呈现金黄色的透光效果。

动态表现
添加自然的微风摆动，不同叶团具有轻微的时间差。

整体追求温暖、治愈、细腻的动画电影美术质感，避免规则几何树冠、明显的低多边形切面和过于均匀的颜色。
```

![同一组三棵树的逆光效果](episodes/004/West.png)

<a id="install"></a>
### 在电脑上使用

1. 准备 Blender。本期在 Windows 和 Blender 5.2.2 上实测。
2. [下载第 004 期 ZIP](https://github.com/beastboy001/YangYu-GameDev-Toolkit/releases/download/ep004-v1.0.0/yangyu-stylized-tree.zip)，解压后保留整个 `yangyu-stylized-tree` 文件夹，里面有 `SKILL.md`、提示词和三个脚本。
3. 在 Codex 里打开解压后的文件夹，发送下面这句话。也可以把文件夹复制到个人技能目录 `~/.codex/skills/` 后开启新会话。

```text
请阅读这个文件夹里的 SKILL.md，检查脚本后，用本机 Blender 在独立后台进程运行 scripts/episode04.py，在新的空目录里生成视频里的手绘橡树。完成后给我看日光和逆光渲染图，并告诉我 .blend 文件的位置。
```

### 选择想看的效果

| 想做什么 | 运行哪个脚本 | 找哪个文件 |
| --- | --- | --- |
| 复现视频里的单棵绿橡 | episode04.py | Prompt.blend、tree_01.png、tree_61.png |
| 一次生成绿橡、樱花、秋枫 | paint.py | Painter.blend、Day.png、West.png |
| 比较法线或导出游戏模型 | grow.py | Grove.blend，加 `--export` 导出 GLB 和 FBX |

**直接用 PowerShell 运行**　先在解压后的 `yangyu-stylized-tree` 文件夹打开终端。下面的示例使用 Blender 5.2 默认路径，其他安装位置请修改第一行。

```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$out = Join-Path $PWD ("tree-" + (Get-Date -Format yyyyMMdd-HHmmss))
& $blender -b --factory-startup --python-exit-code 1 -P ".\scripts\episode04.py" -- --out $out
```

脚本会清空运行进程的初始场景，请用上面的独立进程运行，保留你正在编辑的场景。打开生成的工程，切换到第 1 帧和第 61 帧，按 F12 看日光和逆光。

本期的 AI 助手根据提示词编写和调整脚本。单树脚本已经包含具体造型和材质实现，只改提示词文件不会自动重写模型。视频里的打字生长、画笔上色和太阳拖动是另用 WebGL 制作的讲解动画。压缩包提供 Blender 生成工具和提示词。

[查看参数和更多预设](episodes/004/yangyu-stylized-tree/SKILL.md) · [下载纯文本提示词](https://github.com/beastboy001/YangYu-GameDev-Toolkit/releases/download/ep004-v1.0.0/prompt-zh.txt)
