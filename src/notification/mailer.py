"""
邮件发送核心模块
支持SMTP/SSL/HTML/附件
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from email.utils import formataddr
from pathlib import Path
from typing import List, Dict, Optional, Union
import yaml
from dataclasses import dataclass
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from config.logging_config import logger


@dataclass
class EmailConfig:
    """邮箱配置数据类"""
    smtp_server: str
    smtp_port: int
    sender_email: str
    sender_password: str
    sender_name: str = "抖音分析系统"
    use_tls: bool = True
    use_ssl: bool = False  # SSL通常用于465端口，TLS用于587端口


class MailSender:
    """
    邮件发送器
    支持HTML邮件、附件、抄送/密送
    """

    # 常见邮箱SMTP配置预设
    PRESET_PROVIDERS = {
        'qq': {
            'smtp_server': 'smtp.qq.com',
            'smtp_port': 587,
            'use_tls': True,
            'use_ssl': False
        },
        '163': {
            'smtp_server': 'smtp.163.com',
            'smtp_port': 465,
            'use_tls': False,
            'use_ssl': True
        },
        '126': {
            'smtp_server': 'smtp.126.com',
            'smtp_port': 465,
            'use_tls': False,
            'use_ssl': True
        },
        'gmail': {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'use_tls': True,
            'use_ssl': False
        },
        'outlook': {
            'smtp_server': 'smtp.office365.com',
            'smtp_port': 587,
            'use_tls': True,
            'use_ssl': False
        },
        'icloud': {
            'smtp_server': 'smtp.mail.me.com',
            'smtp_port': 587,
            'use_tls': True,
            'use_ssl': False
        }
    }

    def __init__(self, config: Optional[EmailConfig] = None, config_path: Optional[str] = None):
        """
        初始化邮件发送器

        Args:
            config: EmailConfig对象
            config_path: YAML配置文件路径
        """
        if config:
            self.config = config
        elif config_path:
            self.config = self._load_config_from_yaml(config_path)
        else:
            self.config = self._load_config_from_yaml()

        self.smtp = None

    def _load_config_from_yaml(self, path: str = "config.yaml") -> EmailConfig:
        """从YAML加载配置"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)

            email_config = config_data.get('email', {})

            # 检查是否使用预设提供商
            provider = email_config.get('provider')
            if provider and provider in self.PRESET_PROVIDERS:
                preset = self.PRESET_PROVIDERS[provider].copy()
                preset.update({
                    'sender_email': email_config.get('username'),
                    'sender_password': email_config.get('password'),
                    'sender_name': email_config.get('sender_name', '抖音分析系统')
                })
                return EmailConfig(**preset)

            # 自定义配置
            return EmailConfig(
                smtp_server=email_config.get('smtp_server', 'smtp.qq.com'),
                smtp_port=email_config.get('smtp_port', 587),
                sender_email=email_config.get('username'),
                sender_password=email_config.get('password'),
                sender_name=email_config.get('sender_name', '抖音分析系统'),
                use_tls=email_config.get('use_tls', True),
                use_ssl=email_config.get('use_ssl', False)
            )

        except Exception as e:
            logger.error(f"加载邮件配置失败: {e}")
            raise

    def connect(self):
        """建立SMTP连接"""
        try:
            if self.config.use_ssl:
                context = ssl.create_default_context()
                self.smtp = smtplib.SMTP_SSL(
                    self.config.smtp_server,
                    self.config.smtp_port,
                    context=context
                )
            else:
                self.smtp = smtplib.SMTP(
                    self.config.smtp_server,
                    self.config.smtp_port
                )
                self.smtp.ehlo()

                if self.config.use_tls:
                    context = ssl.create_default_context()
                    self.smtp.starttls(context=context)
                    self.smtp.ehlo()

            # 登录
            self.smtp.login(
                self.config.sender_email,
                self.config.sender_password
            )
            logger.info(f"SMTP服务器连接成功: {self.config.smtp_server}")

        except Exception as e:
            logger.error(f"SMTP连接失败: {e}")
            raise

    def disconnect(self):
        """断开连接"""
        if self.smtp:
            try:
                self.smtp.quit()
                logger.debug("SMTP连接已断开")
            except Exception as e:
                logger.warning(f"断开SMTP连接时出错: {e}")

    def send_email(
            self,
            to_emails: Union[str, List[str]],
            subject: str,
            body: str,
            body_type: str = 'html',
            attachments: Optional[List[Union[str, Path]]] = None,
            cc_emails: Optional[Union[str, List[str]]] = None,
            bcc_emails: Optional[Union[str, List[str]]] = None
    ) -> bool:
        """
        发送邮件

        Args:
            to_emails: 收件人邮箱（字符串或列表）
            subject: 邮件主题
            body: 邮件正文
            body_type: 正文类型 ('html' 或 'plain')
            attachments: 附件路径列表
            cc_emails: 抄送邮箱
            bcc_emails: 密送邮箱

        Returns:
            bool: 是否发送成功
        """
        try:
            # 确保连接
            if not self.smtp:
                self.connect()

            # 创建邮件对象
            msg = MIMEMultipart('mixed')
            msg['From'] = formataddr((
                self.config.sender_name,
                self.config.sender_email
            ))

            # 处理收件人
            if isinstance(to_emails, str):
                to_emails = [to_emails]
            msg['To'] = ', '.join(to_emails)

            # 处理抄送
            if cc_emails:
                if isinstance(cc_emails, str):
                    cc_emails = [cc_emails]
                msg['Cc'] = ', '.join(cc_emails)
                to_emails += cc_emails

            # 处理密送
            if bcc_emails:
                if isinstance(bcc_emails, str):
                    bcc_emails = [bcc_emails]
                to_emails += bcc_emails

            msg['Subject'] = subject

            # 添加正文
            if body_type == 'html':
                msg.attach(MIMEText(body, 'html', 'utf-8'))
            else:
                msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # 添加附件
            if attachments:
                for file_path in attachments:
                    self._attach_file(msg, file_path)

            # 发送
            self.smtp.sendmail(
                self.config.sender_email,
                to_emails,
                msg.as_string()
            )

            logger.info(f"邮件发送成功: 收件人={len(to_emails)}, 主题={subject}")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False
        finally:
            self.disconnect()

    def _attach_file(self, msg: MIMEMultipart, file_path: Union[str, Path]):
        """添加附件"""
        file_path = Path(file_path)

        if not file_path.exists():
            logger.warning(f"附件不存在: {file_path}")
            return

        try:
            with open(file_path, 'rb') as f:
                attachment = MIMEBase('application', 'octet-stream')
                attachment.set_payload(f.read())

            encoders.encode_base64(attachment)
            attachment.add_header(
                'Content-Disposition',
                f'attachment; filename="{file_path.name}"'
            )
            msg.attach(attachment)
            logger.debug(f"附件已添加: {file_path.name}")

        except Exception as e:
            logger.error(f"添加附件失败 {file_path}: {e}")

    def send_simple_text(
            self,
            to_email: str,
            subject: str,
            content: str
    ) -> bool:
        """发送纯文本邮件（简写方法）"""
        return self.send_email(
            to_emails=to_email,
            subject=subject,
            body=content,
            body_type='plain'
        )

    def test_connection(self) -> bool:
        """测试邮箱连接"""
        try:
            self.connect()
            self.disconnect()
            logger.info("邮箱连接测试成功")
            return True
        except Exception as e:
            logger.error(f"邮箱连接测试失败: {e}")
            return False


# 使用示例
if __name__ == "__main__":
    # 测试发送
    mailer = MailSender()

    # 测试连接
    if mailer.test_connection():
        print("✅ 邮箱配置正确，连接成功")
    else:
        print("❌ 邮箱配置错误，请检查config.yaml")