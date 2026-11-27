"""User-operated Gmail setup; credentials never pass through the chat."""
import re
import smtplib
import ssl
import threading
import tkinter as tk
from tkinter import ttk
import webbrowser
from email.message import EmailMessage

from app.mail_settings import save_gmail


def main():
    window = tk.Tk()
    window.title('TilÁlem — подключение Gmail')
    window.geometry('650x490')
    window.minsize(560, 460)
    frame = ttk.Frame(window, padding=26)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='Подключение Gmail к сайту', font=('Segoe UI',17,'bold')).pack(anchor='w', pady=(0,12))
    ttk.Label(frame, text='Введите адрес отправителя и отдельный пароль приложения Google.\nОбычный пароль Gmail здесь не используется.', wraplength=570).pack(anchor='w')
    ttk.Button(frame, text='Открыть пароли приложений Google', command=lambda:webbrowser.open('https://myaccount.google.com/apppasswords')).pack(anchor='w', pady=12)
    ttk.Label(frame,text='Ваш Gmail — с него сайт будет отправлять письма:').pack(anchor='w')
    address = ttk.Entry(frame, font=('Segoe UI',12))
    address.pack(fill='x', pady=(5,12))
    ttk.Label(frame,text='Пароль приложения Google — 16 букв:').pack(anchor='w')
    password = ttk.Entry(frame, show='•', font=('Segoe UI',12))
    password.pack(fill='x', pady=(5,12))
    ttk.Label(frame,text='Кнопка отправит проверочное письмо на ваш Gmail. Настройка будет\nсохранена на этом компьютере только после успешной отправки.', wraplength=570).pack(anchor='w')
    status = tk.StringVar(value='Данные не отправляются в чат. Окно можно закрыть без сохранения.')
    ttk.Label(frame, textvariable=status, wraplength=570).pack(anchor='w', pady=12)

    def finish(message, success=False):
        status.set(message)
        button.configure(state='normal')
        if success:
            password.delete(0,'end')

    def submit():
        sender = address.get().strip().lower()
        secret = ''.join(password.get().split())
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', sender) or not re.fullmatch('[A-Za-z]{16}', secret):
            status.set('Введите адрес Gmail и пароль приложения Google из 16 букв.')
            return
        button.configure(state='disabled')
        status.set('Проверяю подключение и отправляю письмо…')
        def worker():
            try:
                message = EmailMessage()
                message['Subject'] = 'TilÁlem: почта подключена'
                message['From'] = message['To'] = sender
                message.set_content('Проверочное письмо TilÁlem. Теперь сайт может отправлять письма для восстановления пароля.\nОткройте http://127.0.0.1:8000/forgot-password и укажите почту, с которой зарегистрирован аккаунт сайта.')
                with smtplib.SMTP_SSL('smtp.gmail.com',465,context=ssl.create_default_context(),timeout=15) as smtp:
                    smtp.login(sender,secret)
                    smtp.send_message(message)
                save_gmail(sender,secret)
            except smtplib.SMTPAuthenticationError:
                result='Google не принял пароль. Используйте пароль приложения Google, а не обычный пароль Gmail.'
            except (OSError,ValueError,smtplib.SMTPException):
                result='Не удалось подключить Gmail или сохранить настройку. Проверьте интернет и повторите. Данные не сохранены.'
            else:
                window.after(0,lambda:finish('Gmail подключён. Проверочное письмо отправлено. На сайте теперь можно запросить восстановление пароля.',True))
                return
            window.after(0,lambda:finish(result))
        threading.Thread(target=worker,daemon=True).start()
    button = ttk.Button(frame,text='Подключить Gmail и отправить проверочное письмо',command=submit)
    button.pack(fill='x',pady=6)
    window.mainloop()


if __name__ == '__main__':
    main()
