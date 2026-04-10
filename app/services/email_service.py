import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import Config

class EmailService:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.username = Config.SMTP_USER
        self.password = Config.SMTP_PASS
        self.from_email = Config.SMTP_FROM

    def send_reset_code(self, to_email: str, code: str):
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Réinitialisation de votre mot de passe - Blog Personnel"
        msg["From"] = self.from_email
        msg["To"] = to_email

        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; rounded: 10px;">
              <h2 style="color: #2563eb; text-align: center;">Réinitialisation de mot de passe</h2>
              <p>Bonjour,</p>
              <p>Vous avez demandé la réinitialisation de votre mot de passe pour votre compte sur <strong>Blog Personnel</strong>.</p>
              <p>Voici votre code de vérification à 6 chiffres :</p>
              <div style="text-align: center; margin: 30px 0;">
                <span style="font-size: 32px; font-weight: bold; letter-spacing: 5px; background: #f3f4f6; padding: 10px 20px; border-radius: 5px; color: #1e3a8a;">
                  {code}
                </span>
              </div>
              <p>Ce code est valable pour une durée limitée. Si vous n'êtes pas à l'origine de cette demande, veuillez ignorer cet email.</p>
              <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
              <p style="font-size: 12px; color: #888; text-align: center;">
                Ceci est un message automatique, merci de ne pas y répondre.
              </p>
            </div>
          </body>
        </html>
        """
        
        part = MIMEText(html, "html")
        msg.attach(part)

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.username, to_email, msg.as_string())
            return True
        except Exception as e:
            print(f"[ERROR] Impossible d'envoyer l'email : {str(e)}")
            import traceback
            traceback.print_exc()
            return False
