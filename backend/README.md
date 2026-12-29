# Interview Reflection API

答辩错题本的后端 API。

## 开发

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

访问：

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- 健康检查: http://127.0.0.1:8000/api/v1/health

## 测试

```powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m ruff check app tests
```

## 当前接口

- `GET /api/v1/health`
- `POST /api/v1/sessions/preview-text`
- `POST /api/v1/sessions/import`
- `GET /api/v1/sessions`
- `GET /api/v1/sessions/{session_id}`

文字预览接口只识别发言角色、发言数量和疑似问题数量，不保存数据。

创建复盘接口会保存发言、问题组、问题和回答，并使用确定性的 `MockQuestionExtractor` 生成问题标签，不调用真实大模型。

## 数据库迁移

数据库结构由 Alembic 管理，应用启动时不会自动建表。

```powershell
.\.venv\Scripts\alembic upgrade head
```
