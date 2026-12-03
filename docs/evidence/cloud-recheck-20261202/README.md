# 2026-12-02 华为云同机补测

主机为 master-server1，环境见 host.txt。本目录保存Task 0、五次可重复构建、双版本追溯及运行回退的完整补测结果。results.json记录二进制和归档哈希、BUILD_INFO、Go VCS信息及九项断言；report-validation.json核对正文引用与结果。

recheck.py在独立目录克隆课程模板和小组源码，固定模板提交7b63b41…与小组提交989ebe3…，不改动主实验目录。执行前在完整小组克隆运行`git bundle create /tmp/lab1-recheck-source.bundle --all`，并按脚本PATH准备Go 1.26.0。双版本附件来自保留的原Release，通过trace.sh校验和检查主干归属；runtime-recheck.py在18761回环端口依次运行v1.0.1和v1.0.0，并在finally中停止进程。

build1/build2固定所有参数，build3仅修改BUILD_NO，build4/build5仅从原Makefile移除--mtime=@0并间隔至少3秒。源码实验修改最终恢复干净。补测版本号只是构建参数，没有创建tag或修改Release。

旧WSL正文快照另存于LAB1-before-cloud-recheck.md，仅作历史对照，正文以本次同机实测为依据。原发布附件使用Go 1.26.9，本次源码构建使用Go 1.26.0；不比较跨工具链的二进制字节是否一致。
