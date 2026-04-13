import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
import string
from typing import Optional
from config import settings


class EmailService:
    def __init__(self):
        self.smtp_server = settings.smtp_server
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.from_email = settings.from_email
        self.test_mode = settings.smtp_username is None or settings.smtp_password is None
    
    def generate_code(self, length: int = 6) -> str:
        return ''.join(random.choices(string.digits, k=length))
    
    def send_verification_code(self, to_email: str, code: str, code_type: str = "注册") -> bool:
        if self.test_mode:
            print(f"【测试模式】发送验证码到 {to_email}")
            print(f"【测试模式】验证码类型: {code_type}")
            print(f"【测试模式】验证码: {code}")
            print(f"【测试模式】有效期: 5分钟")
            return True
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            if code_type == "注册":
                subject = "多学科问题生成系统 - 注册验证码"
                body = f"""
                <html>
                <body>
                    <h2>欢迎使用多学科问题生成系统</h2>
                    <p>您的注册验证码是：</p>
                    <h1 style="color: #2196F3; font-size: 32px;">{code}</h1>
                    <p>验证码有效期为5分钟，请尽快完成注册。</p>
                    <p>如果这不是您的操作，请忽略此邮件。</p>
                </body>
                </html>
                """
            elif code_type == "找回密码":
                subject = "多学科问题生成系统 - 找回密码验证码"
                body = f"""
                <html>
                <body>
                    <h2>多学科问题生成系统 - 找回密码</h2>
                    <p>您的密码重置验证码是：</p>
                    <h1 style="color: #2196F3; font-size: 32px;">{code}</h1>
                    <p>验证码有效期为5分钟，请尽快完成密码重置。</p>
                    <p>如果这不是您的操作，请忽略此邮件。</p>
                </body>
                </html>
                """
            else:
                subject = "多学科问题生成系统 - 验证码"
                body = f"""
                <html>
                <body>
                    <h2>多学科问题生成系统</h2>
                    <p>您的验证码是：</p>
                    <h1 style="color: #2196F3; font-size: 32px;">{code}</h1>
                    <p>验证码有效期为5分钟。</p>
                </body>
                </html>
                """
            
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.sendmail(self.from_email, to_email, msg.as_string())
            server.quit()
            
            return True
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False


email_service = EmailService()
