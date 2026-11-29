# 不动点

需要 Bash。

## 寻找不动点

运行示例：

```sh
bash find-fix-point.sh -e python 'print("Hello, World!")'
echo 'console.log("Hello, World!")' | bash find-fix-point.sh -e node -o file.js
cat find-fix-point.sh | bash find-fix-point.sh -e bash -v
```

参数说明：

- 位置参数 `CODE` 指定初始代码，省略时从标准输入读取。如果代码以 `-` 开头，那么需要把参数放到 `--` 后，例如 `bash find-fix-point.sh -e python -- '- x'`
- `-e, --interpreter COMMAND` 指定解释器，必填。可以是命令名或路径，例如 `python`、`node`、`/usr/bin/python3`
- `-a, --interpreter-arg ARG` 传入一个解释器参数，可重复使用。参数按给定顺序放在初始代码之前，例如 `bash find-fix-point.sh -e mawk -a -f '@'`
- `-n, --max-iterations N` 设置迭代上限，默认为 `100`。设为 `N` 会在第 `N+1` 次迭代时报错
- `-o, --output FILE` 指定输出路径，默认为 `file`。已有文件会被覆盖
- `-v, --verbose` 显示每轮的输出，默认关闭。不包括确认不动点的那一轮

## 验证不动点

运行示例：

```sh
bash verify-result.sh -e python
```

参数说明：

- 位置参数 `FILE` 指定要验证的文件路径，默认为 `file`
- `-e, --interpreter COMMAND` 指定解释器，必填
- `-a, --interpreter-arg ARG` 传入一个解释器参数，可重复使用。参数按给定顺序放在文件路径之前