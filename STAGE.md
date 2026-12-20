# 12 D3：全量集成测试与程序设计文档

负责人：D（付林轩）；前置阶段：11 (C3)。

## 本阶段文件

- `tests/test_astviz.py`
- `tests/test_generator_paths.py`
- `tests/test_project.py`
- `tests/test_review_ast.py`
- `tests/test_review_cr.py`
- `tests/test_review_generated.py`
- `tests/test_review_paths.py`
- `tests/test_review_portability.py`
- `tests/test_standalone.py`
- `doc/Program_Design.docx`
- `doc/Program_Design.pdf`
- `doc/verification.json`
- `doc/evidence/tests.log`
- `doc/evidence/demo.log`

## 验证方式

在仓库根目录执行：

```bash
docker compose run --rm -T compiler stage 12
# 或本机 Python：
python3 -B scripts/stage_check.py 12
python3 -B -m unittest discover -s tests -v
```

预期全部 77 项测试用例通过（0 failures / 0 errors / 0 skipped），末尾输出 `STAGE 12: PASS`。
