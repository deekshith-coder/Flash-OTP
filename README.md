# 📧 Email OTP Verification System

A simple and secure Email OTP (One-Time Password) Verification System built using **Python**, **Flask**, and **SMTP (Gmail)**. The application generates a 6-digit OTP, sends it to the user's email, and verifies the entered OTP within a specified expiration time.

---

## 🚀 Features

- Generate a random 6-digit OTP
- Send OTP via Gmail SMTP
- Email format validation
- OTP expiration support
- OTP verification
- Request OTP cooldown protection
- SQLite database integration
- Responsive web interface using HTML & CSS
- Flash messages for user feedback

---

## 🛠️ Technologies Used

- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite
- Gmail SMTP
- HTML5
- CSS3
- Email Validator

---

## 📁 Project Structure

```
email_otp_project/
│
├── static/
│   └── style.css
│
├── templates/
│   └── index.html
│
├── app.py
├── config.py
├── database.py
├── email_service.py
├── models.py
├── otp_service.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/deekshith-coder/email-otp-project.git
cd email-otp-project
```

### 2. Create a virtual environment

Windows

```bash
python -m venv venv
```

### 3. Activate the virtual environment

PowerShell

```powershell
.\venv\Scripts\Activate.ps1
```

Command Prompt

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Configure Gmail SMTP

Enable **Two-Step Verification** on your Google account.

Generate a **Google App Password**.

Set the environment variables.

PowerShell

```powershell
$env:SMTP_EMAIL="yourgmail@gmail.com"
$env:SMTP_PASSWORD="your_google_app_password"
```

---

## ▶️ Run the Project

```bash
python app.py
```

Open your browser and visit

```
http://127.0.0.1:5000
```

---

## 📖 How It Works

1. User enters an email address.
2. The application validates the email.
3. A random 6-digit OTP is generated.
4. OTP is sent to the user's email using Gmail SMTP.
5. User enters the received OTP.
6. The application verifies the OTP.
7. Success or failure message is displayed.

---

## 📦 Dependencies

Install all required packages using:

```bash
pip install -r requirements.txt
```

Main packages include:

- Flask
- Flask-SQLAlchemy
- email-validator

---



## 🔒 Security Notes

- Uses Gmail App Password instead of the Gmail account password.
- SMTP credentials are stored using environment variables.
- OTPs expire after a configured time.
- Request cooldown prevents OTP spam.

---

## 🚧 Future Improvements

- Store SMTP credentials using a `.env` file.
- Password reset via OTP.
- Mobile OTP support.
- JWT authentication.
- User login and registration.
- Rate limiting.
- Docker support.
- Deployment on Render or Railway.

---

## 👨‍💻 Author

**B.Deekshith Reddy**

GitHub: https://github.com/deekshith-coder

---

## 📄 License

This project is created for educational and learning purposes.
