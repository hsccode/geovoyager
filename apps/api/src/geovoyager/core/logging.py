import logging
import sys
from typing import Any

import structlog


def setup_logging(level: str = "INFO", json_logs: bool = False) -> None:
    # ① 这组 processor 是"公共前置加工"，两种日志都要先经过它
    #    作用：把一条日志补全成统一结构的 dict（加时间、级别、logger名、异常栈、上下文）
    shared_processors: list[structlog.typing.Processor] = [
        # 把 contextvars 里的字段（如 request_id、user_id）合并进日志事件
        # 配合 structlog.contextvars.bind_contextvars(request_id=...) 使用
        structlog.contextvars.merge_contextvars,
        # 给事件加 level 字段（info/warning...），来源是 stdlib 的日志级别
        structlog.stdlib.add_log_level,
        # 加 logger 名（即 __name__），方便区分是哪个模块打的
        structlog.stdlib.add_logger_name,
        # 加时间戳，ISO 格式、UTC 时区
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        # 把异常堆栈渲染成字符串放进日志（有 exc_info 时才生效）
        structlog.processors.StackInfoRenderer(),
        # 把 bytes 解码成 str，避免中文/特殊字符乱码
        structlog.processors.UnicodeDecoder(),
    ]

    # ② 配置 structlog 的"全局管道"
    structlog.configure(
        processors=[
            *shared_processors,
            # 关键一步：不要自己渲染，而是把加工好的 dict"打包"成一条
            # 标准库 LogRecord 交给 stdlib 的 ProcessorFormatter 去渲染。
            # 这样 structlog 日志和 stdlib 日志能走同一个 handler/formatter。
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        # 真正创建 logger 时用标准库 Logger（而不是 structlog 默认的 PrintLogger）
        # 好处：能享受 logging 的层级、过滤器、propagate 等机制
        logger_factory=structlog.stdlib.LoggerFactory(),
        # structlog logger 的类型：BoundLogger 支持 .bind() 绑定上下文
        wrapper_class=structlog.stdlib.BoundLogger,
        # 第一次 get_logger 后缓存配置，提升性能（配置改了就需重启/重配）
        cache_logger_on_first_use=True,
    )

    # ③ 最终"渲染器"：决定日志长什么样
    #    json_logs=True  → 生产环境，输出单行 JSON（方便 ELK/Loki 采集）
    #    json_logs=False → 开发环境，彩色控制台易读输出
    renderer: structlog.typing.Processor = (
        structlog.processors.JSONRenderer()
        if json_logs
        else structlog.dev.ConsoleRenderer(colors=True)
    )

    # ④ ProcessorFormatter：stdlib 侧的"总渲染器"
    #    它接管两类日志：
    #      - 来自 structlog 的（已被 wrap_for_formatter 打包）
    #      - 来自 stdlib 的第三方日志（uvicorn/sqlalchemy 等）→ foreign_pre_chain
    formatter = structlog.stdlib.ProcessorFormatter(
        # 只对"外来"（非 structlog 产生的）日志生效：先跑一遍 shared_processors，
        # 让 uvicorn/sqlalchemy 的日志也补上时间戳、级别、异常栈等统一字段
        foreign_pre_chain=shared_processors,
        processors=[
            # 清掉包装时塞进去的内部元信息（如 _logger/_record），避免脏字段输出
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            # 最后用 JSON 或 Console 渲染成字符串
            renderer,
        ],
    )

    # ⑤ 把 formatter 装到 root logger 的 handler 上
    handler = logging.StreamHandler(sys.stdout)  # 输出到 stdout（容器日志标准做法）
    handler.setFormatter(formatter)

    root = logging.getLogger()   # 拿到根 logger，所有日志默认都会冒泡到这里
    root.handlers.clear()        # 清掉可能已存在的默认 handler，避免重复输出
    root.addHandler(handler)     # 挂上我们自己的 handler
    root.setLevel(level)         # 设置全局最低日志级别（"INFO" 等）

    # ⑥ 接管第三方库的 logger，避免"双份输出"或格式不一致
    #    这些库通常自己加了 handler，我们把它们的 handler 清掉，
    #    并设 propagate=True，让日志冒泡到 root，由我们的 handler 统一处理
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "sqlalchemy.engine"):
        lg = logging.getLogger(name)
        lg.handlers.clear()
        lg.propagate = True


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    # 统一入口：返回一个绑定 logger，name 一般是模块的 __name__
    return structlog.get_logger(name)  # type: ignore[no-any-return]