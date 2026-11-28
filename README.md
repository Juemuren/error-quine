# Error Quine

## 背景

Quine 是一种特殊的计算机程序：运行结果就是源代码。

如果源码为 $S$，解释器为 $F$，那么输出就是 $F(S)$。于是构造一个 Quine 程序等价于寻找 $F$ 的不动点：

$$
F(S) = S
$$

Error Quine 是 Quine 的一个特殊子类：程序运行时会出错，并且错误信息就是源代码。

维基百科 <https://esolangs.org/wiki/Error_quine> 里记载了多种语言的 Error Quine 程序，比如 Python 的 Error Quine：

```python
  File "file.py", line 1
    File "file.py", line 1
    ^
IndentationError: unexpected indent
```

不过，由于 Python 的错误信息在一些环境中可能包含 ANSI 控制序列，因此严格意义上，维基百科示例程序的错误信息和源代码并不相同。

本项目在维基百科示例的基础上更进一步：尝试在源代码中也包含 ANSI 控制序列，做到字节级别的相等。最终的判断标准是下列命令返回 `0`：

```sh
cmp file.py <(python file.py 2>&1)
```

## 方法

我们使用迭代法寻找不动点：

- 初始源代码为 $S_0$
- 每次迭代为 $S_{n+1}=F(S_n)$
- 最终达到 $F(S_*)=S_*$

这里的 $S_*$ 就是满足要求的程序。

## 运行

### 生成程序

运行：

```sh
bash find-fix-point.sh
```

参数：

- `--initial` 初始 Python 代码。默认为 `"  x\n"`
- `--max-iterations` 迭代步数上限。默认为 `100`
- `--output` 输出文件路径。默认为 `file.py`

完整帮助信息请运行 `bash find-fix-point.sh --help` 查看。

程序示例为：

```python
  File [35m"/tmp/file.py"[0m, line [35m1[0m
    File [35m"/tmp/file.py"[0m, line [35m1[0m
[1;35mIndentationError[0m: [35munexpected indent[0m
```

上述代码已保存在 [file.example.py](file.example.py) 中。需要复制到 `/tmp/file.py` 后在 `/tmp` 中运行 `python file.py`，才能得到和源代码相同的错误信息。

### 验证结果

运行：

```sh
bash compare-result.sh
```

参数：

- 第一个位置参数 `FILE`，为要验证的程序。默认为 `file.py`

结果示例为：

![result](result.png)
