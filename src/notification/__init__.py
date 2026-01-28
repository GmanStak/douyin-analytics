"""
邮件通知模块
"""
from .mailer import MailSender, EmailConfig
from .report_mailer import ReportMailer

__all__ = ['MailSender', 'EmailConfig', 'ReportMailer']