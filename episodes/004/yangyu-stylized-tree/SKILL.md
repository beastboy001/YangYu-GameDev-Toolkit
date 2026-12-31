---
name: yangyu-stylized-tree
description: 为游戏或作品集使用 Blender 后台生成风格化手绘树木。适合绿橡、樱花、秋枫、梦幻蓝树、枯树、低模树、球形法线实验、三色明暗和逆光展示。
---

# 羊羽风格树

定位用户安装的 Blender 和本 Skill 的 scripts 目录。使用独立后台进程，脚本会清空该进程默认场景。不要在未保存的当前文档中执行。输出到用户工作区的新空目录。

## 手绘光照版
用 Blender 5.2.2 测试。将下列命令中的路径换成本机真实路径。PowerShell 对带引号的可执行文件路径需用调用运算符 &。

    blender -b --factory-startup --python-exit-code 1 -P scripts/paint.py -- --out new_gallery --types oak,sakura,maple --seed 79 --width 1920

模型在 Painter.blend 中。按 F12 查看效果。帧 1、61、121 为日光、左逆光和右逆光，采用预计算顶点色与材质混合。叶片在时间轴上有微风摆动。输出 Day.png、West.png 和 East.png。--detail 加渲单棵与细节图。
--types 支持 oak、sakura、maple、azure，逗号分隔。--density 范围 0.2 至 2，默认 1。--seed 改变造型。参数名和值区分大小写。

## 对比和导出版
需要直接导出 GLB、FBX 或低模与枯树时用下面的命令。

    blender -b --factory-startup --python-exit-code 1 -P scripts/grow.py -- --out new_export --types oak,lowpoly,winter --blend 0.94 --export

grow.py 另支持 lowpoly、winter。对照球形法线时使用两次相同参数，仅改变输出目录和 --blend 0 到 0.94。--sun 为光照水平角度。Grove.blend 使用程序化材质。导出的游戏资产使用静态顶点色，需要引擎材质读取顶点色并双面显示叶片，风动驱动器与着色节点需在引擎另配。

## 第四期实验树
复现视频中单树几何形状时，使用下列脚本。它是针对同目录提示词的具体实现，按关键词开启三阶着色、环境遮蔽近似与风动，不是通用文字解析器。保留提示词.txt 文件。树形、光照和描边可继续修改脚本。

    blender -b --factory-startup --python-exit-code 1 -P scripts/episode04.py -- --out new_oak

检查退出码和渲染图，再交付实际文件。成片另用 WebGL 重绘光照以及程序化逐步生长，脚本不附带视频剪辑工程。
