# SQL RPG Games

两个边玩边练 SQL 和 pandas 的浏览器小游戏，共用同一个题库（67 道题，面试常见题型，题目和数据都是原创改写）。

| 游戏 | 类型 | 入口 |
|---|---|---|
| **Query Quest** | 横版像素跳跃 + 刷装备：8 个连续区域、Q 方块、稀有度装备和光柱、多阶段 Boss、营火存档、错题本复习 | `quest/index.html` |
| **Data Dungeon** | 关卡地图打怪：学习区（先讲再打）+ 面试区，连击、多阶段 Boss、换装 | `game/index.html` |

SQL 在浏览器里用 [sql.js](https://sql.js.org) 运行，pandas 用 [Pyodide](https://pyodide.org)（第一次进 pandas 关卡时下载）。

## 本地运行

需要 Python 3。在仓库根目录：

```bash
python3 -m http.server 8731
```

然后打开 <http://localhost:8731/quest/>（Query Quest）或 <http://localhost:8731/game/>（Data Dungeon）。
进度存在浏览器的 localStorage 里。

> 直接双击 `index.html` 也能打开，但部分浏览器会拦截从 CDN 加载的 sql.js，所以推荐用上面的本地服务器。

## 修改后重新生成

`index.html` 是生成出来的，**不要直接改它**，改下面这些源文件，再运行构建脚本：

```bash
cd game && python3 build.py
```

```bash
cd quest && python3 build.py
```

构建脚本会先把每道题的参考答案真正跑一遍（SQL 用 Python 自带的 sqlite3，pandas 用本机的 pandas），有问题会直接报错，不会生成页面。pandas 检查需要先 `pip install pandas`。

## 文件说明

```
game/
  schema.sql        公司示例数据库（由 make_data.py 生成）
  make_data.py      生成 schema.sql 的脚本（固定随机种子）
  questions.json    面试区题目（w=区域, m=怪物, p=题型, q=题目, a=参考答案, o=是否要求顺序, h=提示, tt=怪物台词, phases=Boss 后续阶段）
  learn.json        学习区课程（多了 t=课程标题, e=讲解, x=示例）
  judge.py          pandas 判题（在 Pyodide 里运行）
  head.part         Data Dungeon 的 <head> 和 CSS
  body.part         Data Dungeon 的页面结构和 JavaScript
  build.py          检查题库并生成 game/index.html
quest/
  head.part         Query Quest 的 <head> 和 CSS
  body.part         Query Quest 的页面和全部游戏逻辑（开场介绍页、地图生成、物理、战斗、装备）
  extra.json        只有 Query Quest 用的额外题目
  zh.json           每道题的中文翻译（题目 q、提示 h，课程还有标题 t 和讲解 e），按 POOLS 里的编号对应
  build.py          区域题库分配（POOLS）、检查，并生成 quest/index.html
```

### 想改点什么，从哪下手

- **只给 Query Quest 加题（推荐）**：在 `quest/extra.json` 末尾照格式加一条，然后在 `quest/build.py` 的 `POOLS` 里用 `X(编号)` 把它分到某个区域（`X(0)` 是 extra.json 里的第 1 题）。不会影响 Data Dungeon。
- **给两个游戏共用的题库加题**：`game/questions.json` 或 `learn.json`。注意 Data Dungeon 要求每个区域最后一题是 Boss，在中间插题会让后面的编号整体后移，`POOLS` 里的 `A数字` 也要跟着改（`A数字` = 面试题，`L数字` = 课程，`A9p0` = 第 9 题 Boss 的第 2 阶段）。构建脚本会检查每道题都被用到且只用一次。
- **调难度/数值**（`quest/body.part`）：最常改的数字集中在 `// ===== Balance` 那几行常量里（开局金币和药水、药水和提示价格、怪物血量和伤害、死亡掉金币比例）。玩家属性公式在 `stats()`，装备数值在 `makeItem()`。
- **改地图**：改 `MAP_SEED` 的数字会得到一张全新的地图。旧存档会自动回到最近的营火，地上的装备也会挪到营火旁边。换完种子最好在浏览器里走一遍，确认没有跳不过去的坑。
- **加题时记得加中文**：在 `quest/zh.json` 里用同样的编号（比如 `A38`）加上 `q` 和 `h`，构建脚本会检查每道题都有翻译。界面上的中英文写在 `tr('English', '中文')` 里。
- **新装备 / 传说装备**：`BASES`、`AFX`（词缀）、`UNIQ`（传说）。传说装备的 `fx` 只能用 `AFX` 里已有的效果名。

### 判题规则

结果先统一成「列 + 行」，数字保留两位小数，NULL 统一处理；依次比较列数、行数、数值；只有题目要求排序（`o: true`）时才比较顺序；列名不比较。
