# Error Quine

## 背景介绍

Quine 是一种特殊的计算机程序：运行结果就是源代码。而 Error Quine 是 Quine 的一个特殊子类：程序运行时会出错，并且错误信息就是源代码。

<https://esolangs.org/wiki/Error_quine> 里记载了多种语言的 Error Quine 程序，比如 Python 的 Error Quine（需要把 `file.py` 替换为文件的绝对路径）：

```python
  File "file.py", line 1
    File "file.py", line 1
    ^
IndentationError: unexpected indent
```

不过，由于 Python 的错误信息在一些环境中可能包含 ANSI 控制序列，因此上述示例的错误信息和源代码并不严格地相同。

本项目在 Error Quine 的基础上做了点调整：

- 尽量不剥离错误信息的 ANSI 控制序列，并允许源代码中包含 ANSI 控制序列
- 不要求程序必须出错，而是将标准输出和标准错误合并，统一视为程序输出
- 要求程序输出和源代码逐字节完全相同

具体的判断标准是，下列命令返回 `0`：

```sh
cmp file <(PYTHON_COLORS=1 python file 2>&1)
```

## 数学原理

如果所有可能的字符集合为 $\Sigma$，那么全体字符串组成的集合就是

```math
\Sigma^\ast = \bigcup_{n=0}^{\infty} \Sigma^n
```

解释器可以视为从 $\Sigma^\ast$ 到 $\Sigma^\ast$ 的函数：

```math
F: \Sigma^\ast \to \Sigma^\ast
```

如果源码为 $S \in \Sigma^\ast$，那么解释器的输出就是 $F(S) \in \Sigma^\ast$。因此 $Q$ 是 Quine 程序等价于 $Q$ 是 $F$ 的不动点：

```math
F(Q) = Q
```

构造一个 Quine 程序就是寻找解释器的一个不动点。可以使用迭代法寻找不动点。

取初始源代码为：

```math
S_0 \in \Sigma^\ast
```

每次迭代可表示为：

```math
F(S_n) = S_{n+1}
```

如果某次迭代满足：

```math
S_{n+1} = S_n
```

那么 $S_n$ 就是求得的不动点。

如果迭代序列 $S_0, S_1, S_2, \cdots$ 无法收敛：

```math
\forall n \in \mathbb{N}: S_{n+1} \neq S_n
```

那么就需要尝试不同的初始源代码。

好消息是，对于 Python，几乎所有字符串都会收敛，详见 [#结果分析](#结果分析)。

## 脚本说明

需要 Python 3.11 或更新的版本。

### 寻找不动点

脚本 [find-fixed-point.py](find-fixed-point.py) 从初始代码开始迭代，每轮运行一次解释器，把输出和错误合并后与当前代码逐字节比较：

- 相同，则找到不动点，返回 `0`
- 不同，则用合并后的结果替换源码，然后判断：
  - 若未达到迭代次数上限且未检测到循环，则进行下一轮迭代
  - 若达到迭代次数上限或检测到循环，则停止迭代，返回 `1`

运行示例：

```sh
python find-fixed-point.py -e python 'print("Hello, World!")'
echo 'console.log("Hello, World!")' | python find-fixed-point.py -e node -o file.js
cat find-fixed-point.py | python find-fixed-point.py -e python -v
```

参数说明：

- 位置参数 `CODE` 指定初始代码，省略时从标准输入读取。如果代码以 `-` 开头，那么需要把参数放到 `--` 后，例如 `python find-fixed-point.py -e python -- '- x'`
- `-e, --interpreter COMMAND` 指定解释器，默认为 `python`。可以是命令名或路径，例如 `node`、`/usr/bin/python3`
- `-a, --interpreter-arg ARG` 传入一个解释器参数，可重复使用。参数会按给定顺序放在解释器之后。以 `-` 开头的参数用 `-a=ARG` 或 `--interpreter-arg=ARG` 传入，例如 `python find-fixed-point.py -e mawk -a=-f '@'`
- `-n, --max-iterations N` 设置迭代次数上限，默认为 `100`。每运行一次解释器算一次迭代，设为 `N` 会在尝试第 `N+1` 次迭代时报错
- `-o, --output FILE` 指定输出路径，默认为 `file`。已有文件会被覆盖
- `-v, --verbose` 显示每轮的输出，默认关闭。包括确认不动点的那一轮

### 验证不动点

脚本 [verify-fixed-point.py](verify-fixed-point.py) 会先读取源码，然后运行解释器，再把输出和错误合并后与源码逐字节比较：

- 相同则输出 `Yes`，返回 `0`
- 不相同则输出 `No`，返回 `1`

运行示例：

```sh
python verify-fixed-point.py -e python
```

参数说明：

- 位置参数 `FILE` 指定要验证的文件路径，默认为 `file`
- `-e, --interpreter COMMAND` 与 [#寻找不动点] 中的同名参数行为相同
- `-a, --interpreter-arg ARG` 与 [#寻找不动点] 中的同名参数行为相同

### 统计不动点

脚本 [sample-fixed-points.py](sample-fixed-points.py) 会生成一批随机字符串，然后寻找其不动点，最后统计收敛情况：

- 分为找到不动点（`fixed_point`）、检测到循环（`cycle`）和达到迭代上限（`max_iterations`）三种情况
- 会计算每种情况的数量和比例，以及找到不动点时需要的迭代次数的分布

运行示例：

```sh
python sample-fixed-points.py -s 42 -l 16 -n 100 --csv results.csv
uv run --script sample-fixed-points.py -s 42 -n 100 --plot summary.png
```

参数说明：

- `-e, --interpreter COMMAND` 与 [#寻找不动点] 中的同名参数行为相同
- `-a, --interpreter-arg ARG` 与 [#寻找不动点] 中的同名参数行为相同
- `-s, --seed SEED` 指定整数作为随机种子，省略时会随机生成
- `-c, --alphabet ALPHABET` 指定抽样字符集合，默认为英文字母、数字、英文标点和空格
- `-l, --length N` 指定每个样本的字符串长度，默认为 `16`
- `-n, --samples N` 指定样本数量，默认为 `100`
- `-m, --max-iterations N` 指定每个样本的迭代次数上限，默认为 `100`
- `-v, --verbose` 显示每个样本的信息，默认关闭。输出信息中包含每个样本的编号、初始字符串、收敛状态和迭代次数
- `--csv FILE` 指定保存逐样本结果的 CSV 文件，省略时不保存结果。CSV 中每行记录种子、样本编号、初始字符串、收敛情况和迭代次数，已有的 CSV 文件会被覆盖
- `--plot FILE` 指定保存结果柱状图的 SVG 或 PNG 文件，省略时不保存图片。绘图功能需要使用 `uv run --script` 运行。收敛状态占比和固定点迭代次数占比保存到同一张图片里，已有的图片文件会被覆盖

## 程序示例

以下命令均在仓库根目录运行。

本机的 OS 为 `Ubuntu 24.04.5 LTS`，Locale 为 `C.UTF-8`。

### Python

源文件见 [python](examples/python)。

已用本机的 Python 3.14.5 验证。

由于错误信息中包含文件的绝对路径，因此复现时需要拷贝到指定路径。

```sh
cp examples/python /tmp/file.py
python verify-fixed-point.py -e python /tmp/file.py
```

### Node.js

源文件见 [node](examples/node)。

已用本机的 Node.js v26.1.0 验证。

由于错误信息中包含版本号，因此复现时必须使用 Node.js v26.1.0。

由于错误信息中包含文件的绝对路径，因此复现时需要拷贝到指定路径。

```sh
cp examples/node /tmp/file.js
python verify-fixed-point.py -e node /tmp/file.js
```

### Deno

源文件见 [deno](examples/deno)。

已用本机的 Deno 2.9.8 验证。

由于错误信息中包含文件的绝对路径，因此复现时需要拷贝到指定路径。

```sh
cp examples/deno /tmp/file.deno
python verify-fixed-point.py -e deno /tmp/file.deno
```

### Bash

源文件见 [bash](examples/bash)。

已用本机的 Bash 5.2.21(1)-release 验证。

```sh
python verify-fixed-point.py -e bash examples/bash
```

### Zsh

源文件见 [zsh](examples/zsh)。

已用本机的 Zsh 5.9 验证。

```sh
python verify-fixed-point.py -e zsh examples/zsh
```

### Dash

源文件见 [dash](examples/dash)。

已用本机的 Dash 0.5.12 验证。

```sh
python verify-fixed-point.py -e dash examples/dash
```

### Perl

源文件见 [perl](examples/perl)。

已用本机的 Perl 5.38.2 验证。

```sh
python verify-fixed-point.py -e perl examples/perl
```

### LuaJIT

源文件见 [luajit](examples/luajit)。

已用本机的 LuaJIT 2.1.1795119671 验证。

```sh
python verify-fixed-point.py -e luajit examples/luajit
```

### mawk

源文件见 [mawk](examples/mawk)。

已用本机的 mawk 1.3.4 20240123 验证。

```bash
python verify-fixed-point.py -e mawk -a=-f examples/mawk
```

### GNU sed

源文件见 [sed](examples/sed)。

已用本机的 GNU sed 4.9 验证。

```bash
python verify-fixed-point.py -e sed -a=-n -a=-f examples/sed
```

### jq

源文件见 [jq](examples/jq)。

已用本机的 jq 1.8.2 验证。

```bash
python verify-fixed-point.py -e jq -a=-n -a=-f examples/jq
```

### GNU Make

源文件见 [make](examples/make)。

已用本机的 GNU Make 4.3 验证。

```bash
python verify-fixed-point.py -e make -a=-f examples/make
```

## 结果分析

下面基于 Python 的结果进行分析。

### 收敛到不动点

大多数程序都可以在迭代过程中收敛到不动点。

比如经典的入门程序：

```python
print("Hello, World!")
```

查看如何从初始值迭代到不动点：

```sh
python find-fixed-point.py -e python -v 'print("Hello, World!")'
```

1. 第一次迭代后输出 `Hello, World!`
2. 第二次迭代把 `Hello, World!` 作为程序运行，不出意外地报错了
3. 第三次迭代把错误信息作为程序运行，得到新的错误信息
4. 第四次迭代把新的错误信息作为程序运行，此时输出的错误信息和作为程序的错误信息相同，因此找到了不动点

统计随机字符串的收敛情况：

```sh
python sample-fixed-points.py -s 42 -l 16 -n 100 -v
```

最终的收敛情况是：

- 找到不动点：`100` 个，占比 `100%`
- 检测到循环：`0` 个，占比 `0.00%`
- 达到迭代次数上限：`0` 个，占比 `0.00%`

而找到不动点时，迭代次数的分布为：

- 2 次：`1` 个，占比 `1.00%`
- 3 次：`93` 个，占比 `93.00%`
- 5 次：`6` 个，占比 `6.00%`

逐样本结果已保存在 [python.csv](examples/python.csv) 中。

收敛情况占比和迭代次数占比的柱状图为：

![python.png](examples/python.png)

### 不重复变化

如果程序每次输出都不相同，那么就无法收敛到不动点。

比如下面的程序，每次都会给字符串 `x` 追加一个 `a`：

```python
s = "s=%r;x=%r;print(s%%(s,x+chr(97)))"
x = ""
print(s % (s, x + chr(97)))
```

查看从初始值开始的数次迭代：

```bash
python find-fixed-point.py -e python -v -n 3 "s='s=%r;x=%r;print(s%%(s,x+chr(97)))';x='';print(s%(s,x+chr(97)))"
```

`x` 依次为 `''`、`'a'`、`'aa'`、`'aaa'`，不断变长。在没有迭代次数和资源限制的情况下，源码可以一直变化且永不重复。

### 循环变化

如果程序的输出存在循环周期，那么也无法收敛到不动点。

比如下面的程序，每次都会把其中的 `n` 替换为 `1-n`：

```python
s = "s=%r;n=%d;print(s%%(s,1-n))"
n = 0
print(s % (s, 1 - n))
```

查看从初始值开始的迭代：

```bash
python find-fixed-point.py -e python -v "s='s=%r;n=%d;print(s%%(s,1-n))';n=0;print(s%(s,1-n))"
```

`n` 依次为 `0`、`1`、`0`，形成周期为 2 的循环。如果不在检测到循环时提前终止迭代，那么源码可以一直循环变化。

## 控制收敛次数

对于一个可收敛的初始文本，若其迭代次数为 $n$，则可以构造出任意 $x\ge n$ 次才能收敛的程序。

比如，`Hello, World!` 需要 3 次达到收敛：

```sh
python find-fixed-point.py -e python 'Hello, World!' -v
```

用 `print(...)` 包裹后，需要 4 次才能收敛：

```sh
python find-fixed-point.py -e python 'print("Hello, World!")' -v
```

用 `print(...)` 继续嵌套，需要 5 次才能收敛：

```sh
python find-fixed-point.py -e python 'print("print(\"Hello, World!\")")' -v
```

用 `print(...)` 再次嵌套，需要 6 次才能收敛：

```sh
python find-fixed-point.py -e python 'print("print(\"print(\\\"Hello, World!\\\")\")")' -v
```

不过，随着嵌套深度的增加，内部转义会变得越来越复杂。

脚本 [generate-nested-program.py](generate-nested-program.py) 可以用于生成这种程序：

```sh
python generate-nested-program.py 5 | python find-fixed-point.py -e python -v
```

这个程序嵌套了 5 层，因此需要 8 次才能收敛。

`generate-nested-program.py` 支持修改初始文本、嵌套模板和转义规则：

- 用 `--seed SEED` 设置初始文本为 `SEED`
- 用 `--template TEMPLATE` 设置嵌套模板为 `TEMPLATE`。`TEMPLATE` 里用 `{{}}` 表示已有的文本
- 用 `--escaper PROGRAM` 设置转义器为 `PROGRAM`。`PROGRAM` 是一个外部程序，原来的 `{{}}` 按 UTF-8 编码后作为 `PROGRAM` 的输入，`PROGRAM` 的输出按 UTF-8 解码后替换嵌套模板中的 `{{}}`。省略时按照 JSON 转义规则进行转义

比如，生成一个嵌套 5 层的 `console.log(...)` 程序，然后用 Node.js 解释器求解不动点：

```sh
python generate-nested-program.py 5 --template 'console.log({{}})' | python find-fixed-point.py -e node -v
```

另外，默认的 JSON 转义会让文本长度随嵌套深度的增加而指数上升。有一种线性增长的方法，需要使用 `cat` 作为转义器：

```sh
python generate-nested-program.py 50 --template "print(open(__file__).read().partition(chr(35))[2],end='')#{{}}" --escaper cat | python find-fixed-point.py -e python -v
```

## 寻找不动点脚本的不动点

如果把 `python find-fixed-point.py -v` 整体视作一个解释器 $F^{(1)}$，那么 $F^{(1)}$ 也可以尝试寻找不动点！

用于寻找和验证 $F^{(1)}$ 不动点的命令是：

```sh
level1='exec python find-fixed-point.py -v -o "$0.0" < "$0"'
python find-fixed-point.py -e sh -a=-c -a="$level1" -o file.1 'Hello, World!'
python verify-fixed-point.py -e sh -a=-c -a="$level1" file.1
```

初始文本是 `'Hello, World!'`，得到的不动点保存在 `file.1` 中。

每次迭代调用 `sh -c "$level1" file.1`，其中 `file.1` 替换了 `$0`。所以实际运行的是 `python find-fixed-point.py -v -o file.1.0 < file.1`。

`python find-fixed-point.py -v -o file.1.0 < file.1` 会开始一个新的内层迭代：从 `file.1` 读取初始文本，并在 `file.1.0` 中迭代。

还可以做更邪恶的事情！寻找 $F^{(1)}$ 不动点的整个搜索过程也可以视为一个解释器 $F^{(2)}$，于是能够继续找 $F^{(2)}$ 的不动点！

用于寻找和验证 $F^{(2)}$ 不动点的命令是：

```sh
level1='exec python find-fixed-point.py -v -o "$0.0" < "$0"'
level2='exec python find-fixed-point.py -v -e sh -a=-c -a="$0" -o "$1.1" < "$1"'
python find-fixed-point.py -e sh -a=-c -a="$level2" -a="$level1" -o file.2 'Hello, World!'
python verify-fixed-point.py -e sh -a=-c -a="$level2" -a="$level1" file.2
```

初始文本是 `'Hello, World!'`，得到的不动点保存在 `file.2` 中。

每次迭代调用 `sh -c "$level2" "$level1" file.2`，其中 `$0` 是 `$level1` 的值，`$1` 是 `file.2`。所以实际运行的是：`python find-fixed-point.py -v -e sh -a=-c -a="$level1" -o file.2.1 < file.2`。

`python find-fixed-point.py -v -e sh -a=-c -a="$level1" -o file.2.1 < file.2` 会开始一个新的内层迭代：从 `file.2` 读取初始文本，在 `file.2.1` 中迭代；而内层迭代的每次迭代又会开始一个更内层的迭代，调用 `sh -c "$level1" file.2.1`，实际运行的是 `python find-fixed-point.py -v -o file.2.1.0 < file.2.1`。

没错，还可以嵌套！如果把寻找 $F^{(2)}$ 不动点的整个搜索过程视为一个解释器 $F^{(3)}$，那么能够继续找 $F^{(3)}$ 的不动点！如有兴趣可自行尝试！
