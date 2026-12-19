# Contributing · 参与改进

Have a missing page? A minimal HTML link chain is more useful than an entire site dump. Start with the missing-page issue template. For a code change, add a small offline regression test like those in [test_explore.py](tests/test_explore.py). Run both commands from the project root.

如果有页面没抓到，可以先用漏页反馈模板说明它在哪个链接之后消失。用几个虚构页面就能复现最好。修改代码时请补上离线回归测试，从项目根目录执行以下命令。

~~~sh
python -m unittest discover -s tests -v
python scripts/explore.py --demo --out my-run
~~~

Use a fresh output directory. Share only fictional or scrubbed examples. Keep generated site data and credentials out of commits.
每次请使用新目录。提交前删除真实站点的采集数据、凭据及个人信息。
