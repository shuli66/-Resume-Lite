from sqlalchemy import create_engine, Column, String, Boolean, Integer, Text, DateTime
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from datetime import datetime
import os
import sqlite3

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resume.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class UserResume(Base):
    __tablename__ = "user_resumes"
    id = Column(String, primary_key=True, index=True)  # 简历 ID (UUID)
    title = Column(String, default="我的简历")
    resume_json = Column(Text, nullable=False)  # 完整 JSON
    is_draft = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WebsiteConfig(Base):
    __tablename__ = "website_config"
    id = Column(Integer, primary_key=True, default=1)
    website_title = Column(String, default="猫步简历")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    migrate_user_resumes_table()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    # 初始化网站配置（只插入一次）
    if not db.query(WebsiteConfig).first():
        db.add(WebsiteConfig())
        db.commit()
    db.close()


def migrate_user_resumes_table():
    if not DATABASE_URL.startswith("sqlite:///"):
        return

    db_path = DATABASE_URL.replace("sqlite:///", "", 1)
    if not os.path.exists(db_path):
        return

    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='user_resumes'"
        )
        if not cursor.fetchone():
            return

        cursor.execute("PRAGMA table_info(user_resumes)")
        columns = [row[1] for row in cursor.fetchall()]
        if "user_email" not in columns:
            return

        cursor.execute("ALTER TABLE user_resumes RENAME TO user_resumes_legacy")
        cursor.execute(
            """
            CREATE TABLE user_resumes (
                id TEXT PRIMARY KEY,
                title TEXT,
                resume_json TEXT NOT NULL,
                is_draft BOOLEAN DEFAULT 1,
                created_at DATETIME,
                updated_at DATETIME
            )
            """
        )
        cursor.execute(
            """
            INSERT INTO user_resumes (id, title, resume_json, is_draft, created_at, updated_at)
            SELECT
                id,
                COALESCE(title, '我的简历'),
                resume_json,
                COALESCE(is_draft, 1),
                COALESCE(created_at, CURRENT_TIMESTAMP),
                COALESCE(updated_at, CURRENT_TIMESTAMP)
            FROM user_resumes_legacy
            """
        )
        cursor.execute("DROP TABLE user_resumes_legacy")
        conn.commit()
    finally:
        conn.close()
