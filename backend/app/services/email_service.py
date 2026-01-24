"""
Email service for sending emails (development mode: logs only)
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime
import json

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """
    Email service for sending various types of emails

    In development mode, emails are logged instead of being sent.
    In production, this should be replaced with actual email sending logic
    using services like SendGrid, AWS SES, or SMTP.
    """

    def __init__(self):
        """Initialize email service"""
        self.is_development = settings.ENVIRONMENT == "development"
        self.from_email = settings.EMAIL_FROM
        self.from_name = settings.EMAIL_FROM_NAME

    def send_email(
        self,
        to_email: str,
        subject: str,
        body_html: str,
        body_text: Optional[str] = None,
        attachments: Optional[list] = None
    ) -> bool:
        """
        Send an email

        Args:
            to_email: Recipient email address
            subject: Email subject
            body_html: HTML body content
            body_text: Plain text body content (optional)
            attachments: List of attachments (optional)

        Returns:
            True if email was sent successfully, False otherwise
        """
        email_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "from": f"{self.from_name} <{self.from_email}>",
            "to": to_email,
            "subject": subject,
            "body_html_length": len(body_html),
            "has_text_body": body_text is not None,
            "attachments_count": len(attachments) if attachments else 0
        }

        if self.is_development:
            # 개발 환경: 이메일을 로그로 출력
            logger.info("=" * 60)
            logger.info("📧 EMAIL SENT (DEVELOPMENT MODE)")
            logger.info("=" * 60)
            logger.info(f"From: {email_data['from']}")
            logger.info(f"To: {to_email}")
            logger.info(f"Subject: {subject}")
            logger.info("-" * 60)
            logger.info("HTML Body:")
            logger.info(body_html)
            if body_text:
                logger.info("-" * 60)
                logger.info("Text Body:")
                logger.info(body_text)
            logger.info("=" * 60)
            return True
        else:
            # 프로덕션 환경: 실제 이메일 발송 로직
            # TODO: Implement actual email sending using preferred service
            # Example: SendGrid, AWS SES, SMTP, etc.
            logger.warning("Production email sending not implemented yet")
            return False

    def send_verification_email(self, to_email: str, username: str, verification_token: str) -> bool:
        """
        Send email verification email

        Args:
            to_email: User's email address
            username: User's username
            verification_token: Email verification token

        Returns:
            True if email was sent successfully
        """
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"

        subject = "이메일 인증을 완료해주세요"

        body_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f7f7f7; padding: 30px; border: 1px solid #e0e0e0; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>이메일 인증</h1>
                </div>
                <div class="content">
                    <h2>안녕하세요, {username}님!</h2>
                    <p>Ankio에 가입해 주셔서 감사합니다.</p>
                    <p>아래 버튼을 클릭하여 이메일 인증을 완료해주세요:</p>
                    <center>
                        <a href="{verification_url}" class="button">이메일 인증하기</a>
                    </center>
                    <p>또는 아래 링크를 복사하여 브라우저에 붙여넣으세요:</p>
                    <p style="word-break: break-all; background: #fff; padding: 10px; border: 1px solid #ddd; border-radius: 5px;">
                        {verification_url}
                    </p>
                    <p><strong>이 링크는 24시간 동안 유효합니다.</strong></p>
                    <div class="footer">
                        <p>이 이메일은 자동으로 발송되었습니다. 회신하지 마세요.</p>
                        <p>© 2024 Ankio. All rights reserved.</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """

        body_text = f"""
        안녕하세요, {username}님!

        Ankio에 가입해 주셔서 감사합니다.

        아래 링크를 클릭하여 이메일 인증을 완료해주세요:
        {verification_url}

        이 링크는 24시간 동안 유효합니다.

        감사합니다.
        Ankio 팀
        """

        return self.send_email(to_email, subject, body_html, body_text)

    def send_password_reset_email(self, to_email: str, username: str, reset_token: str) -> bool:
        """
        Send password reset email

        Args:
            to_email: User's email address
            username: User's username
            reset_token: Password reset token

        Returns:
            True if email was sent successfully
        """
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"

        subject = "비밀번호 재설정 요청"

        body_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f7f7f7; padding: 30px; border: 1px solid #e0e0e0; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #f5576c; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .warning {{ background: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>비밀번호 재설정</h1>
                </div>
                <div class="content">
                    <h2>안녕하세요, {username}님!</h2>
                    <p>비밀번호 재설정을 요청하셨습니다.</p>
                    <p>아래 버튼을 클릭하여 새 비밀번호를 설정하세요:</p>
                    <center>
                        <a href="{reset_url}" class="button">비밀번호 재설정</a>
                    </center>
                    <p>또는 아래 링크를 복사하여 브라우저에 붙여넣으세요:</p>
                    <p style="word-break: break-all; background: #fff; padding: 10px; border: 1px solid #ddd; border-radius: 5px;">
                        {reset_url}
                    </p>
                    <div class="warning">
                        <strong>⚠️ 주의:</strong>
                        <ul>
                            <li>이 링크는 1시간 동안만 유효합니다.</li>
                            <li>비밀번호 재설정을 요청하지 않으셨다면 이 이메일을 무시하세요.</li>
                            <li>계정이 안전하지 않다고 생각되면 즉시 비밀번호를 변경하세요.</li>
                        </ul>
                    </div>
                    <div class="footer">
                        <p>이 이메일은 자동으로 발송되었습니다. 회신하지 마세요.</p>
                        <p>© 2024 Ankio. All rights reserved.</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """

        body_text = f"""
        안녕하세요, {username}님!

        비밀번호 재설정을 요청하셨습니다.

        아래 링크를 클릭하여 새 비밀번호를 설정하세요:
        {reset_url}

        이 링크는 1시간 동안만 유효합니다.

        비밀번호 재설정을 요청하지 않으셨다면 이 이메일을 무시하세요.

        감사합니다.
        Ankio 팀
        """

        return self.send_email(to_email, subject, body_html, body_text)

    def send_welcome_email(self, to_email: str, username: str) -> bool:
        """
        Send welcome email to new user

        Args:
            to_email: User's email address
            username: User's username

        Returns:
            True if email was sent successfully
        """
        subject = f"Ankio에 오신 것을 환영합니다, {username}님!"

        body_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f7f7f7; padding: 30px; border: 1px solid #e0e0e0; border-radius: 0 0 10px 10px; }}
                .feature {{ background: white; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #667eea; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 환영합니다!</h1>
                </div>
                <div class="content">
                    <h2>안녕하세요, {username}님!</h2>
                    <p>Ankio 커뮤니티에 가입해 주셔서 감사합니다.</p>

                    <h3>시작하기 전에...</h3>
                    <div class="feature">
                        <strong>프로필 완성하기</strong>
                        <p>프로필을 완성하여 다른 사용자들과 소통해보세요.</p>
                    </div>
                    <div class="feature">
                        <strong>첫 게시물 작성하기</strong>
                        <p>여러분의 이야기를 공유해주세요.</p>
                    </div>
                    <div class="feature">
                        <strong>커뮤니티 둘러보기</strong>
                        <p>다양한 주제의 커뮤니티를 탐험해보세요.</p>
                    </div>

                    <center>
                        <a href="{settings.FRONTEND_URL}/dashboard" class="button">대시보드 바로가기</a>
                    </center>

                    <div class="footer">
                        <p>질문이 있으시면 언제든 문의해주세요.</p>
                        <p>© 2024 Ankio. All rights reserved.</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """

        body_text = f"""
        안녕하세요, {username}님!

        Ankio 커뮤니티에 가입해 주셔서 감사합니다.

        시작하기:
        - 프로필 완성하기
        - 첫 게시물 작성하기
        - 커뮤니티 둘러보기

        대시보드: {settings.FRONTEND_URL}/dashboard

        질문이 있으시면 언제든 문의해주세요.

        감사합니다.
        Ankio 팀
        """

        return self.send_email(to_email, subject, body_html, body_text)

    def send_account_deleted_email(self, to_email: str, username: str) -> bool:
        """
        Send account deletion confirmation email

        Args:
            to_email: User's email address
            username: User's username

        Returns:
            True if email was sent successfully
        """
        subject = "계정이 삭제되었습니다"

        body_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: #6c757d; color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f7f7f7; padding: 30px; border: 1px solid #e0e0e0; border-radius: 0 0 10px 10px; }}
                .footer {{ text-align: center; color: #888; font-size: 12px; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>계정 삭제 완료</h1>
                </div>
                <div class="content">
                    <h2>안녕하세요, {username}님</h2>
                    <p>귀하의 Ankio 계정이 성공적으로 삭제되었습니다.</p>
                    <p>그동안 Ankio를 이용해 주셔서 감사합니다.</p>
                    <p>언제든 다시 가입하실 수 있으며, 더 나은 서비스로 찾아뵙겠습니다.</p>
                    <div class="footer">
                        <p>© 2024 Ankio. All rights reserved.</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """

        body_text = f"""
        안녕하세요, {username}님

        귀하의 Ankio 계정이 성공적으로 삭제되었습니다.

        그동안 Ankio를 이용해 주셔서 감사합니다.

        언제든 다시 가입하실 수 있으며, 더 나은 서비스로 찾아뵙겠습니다.

        감사합니다.
        Ankio 팀
        """

        return self.send_email(to_email, subject, body_html, body_text)