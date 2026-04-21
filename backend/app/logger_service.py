import logging
from datetime import datetime
from sqlalchemy.orm import Session
from typing import Optional

from app.database import SystemLog, SessionLocal

logger = logging.getLogger(__name__)


class LogService:
    @staticmethod
    def log_info(module: str, message: str):
        logger.info(f"[{module}] {message}")
        LogService._save_log("INFO", module, message)

    @staticmethod
    def log_warning(module: str, message: str):
        logger.warning(f"[{module}] {message}")
        LogService._save_log("WARNING", module, message)

    @staticmethod
    def log_error(module: str, message: str):
        logger.error(f"[{module}] {message}")
        LogService._save_log("ERROR", module, message)

    @staticmethod
    def log_debug(module: str, message: str):
        logger.debug(f"[{module}] {message}")

    @staticmethod
    def _save_log(log_level: str, module: str, message: str):
        try:
            db = SessionLocal()
            log = SystemLog(
                log_level=log_level,
                module=module,
                message=message,
                created_at=datetime.utcnow()
            )
            db.add(log)
            db.commit()
            db.close()
        except Exception as e:
            logger.error(f"保存日志失败: {str(e)}")

    @staticmethod
    def get_logs(
        db: Session,
        log_level: Optional[str] = None,
        module: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20
    ):
        query = db.query(SystemLog)

        if log_level:
            query = query.filter(SystemLog.log_level == log_level)
        if module:
            query = query.filter(SystemLog.module == module)
        if start_time:
            query = query.filter(SystemLog.created_at >= start_time)
        if end_time:
            query = query.filter(SystemLog.created_at <= end_time)

        total = query.count()
        logs = query.order_by(SystemLog.created_at.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return {
            "items": logs,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }


log_service = LogService()


def get_log_service() -> LogService:
    return log_service
