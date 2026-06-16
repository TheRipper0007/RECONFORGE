from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean
from sqlalchemy.sql import func
from .database import Base

class ScanTask(Base):
    __tablename__ = "scan_tasks"

    id = Column(Integer, primary_key=True, index=True)
    target_domain = Column(String, index=True)
    status = Column(String, default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    results = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)

class Subdomain(Base):
    __tablename__ = "subdomains"

    id = Column(Integer, primary_key=True)
    scan_id = Column(Integer, index=True)
    subdomain = Column(String)
    is_alive = Column(Boolean, default=False)
    status_code = Column(Integer, nullable=True)
    title = Column(String, nullable=True)

class Vulnerability(Base):
    __tablename__ = "vulnerabilities"

    id = Column(Integer, primary_key=True)
    scan_id = Column(Integer, index=True)
    url = Column(String)
    name = Column(String)
    severity = Column(String)  # low, medium, high, critical
    description = Column(Text)
    remediation = Column(Text, nullable=True)