LeaveFlow — Flask Leave Manager
A web application for managing employee leave requests. Employees apply for leave and track their balance, while a manager reviews applications and approves or rejects them.
Features
- Employee and manager login with separate dashboards.
- Login block for 5 minutes after three failed attempts.
- Initial allowance of 12 leave days per employee.
- Date validation and overlap prevention for Pending and Approved leave.
- Automatic leave-day calculation excluding Sundays.
- Balance deduction on approval and protection against repeated approvals.
- Request history with Pending, Approved and Rejected status.
- Logout, protected routes and CSRF-protected forms.
- Responsive interface with a leave-day preview.
Technologies
Component	Technology
Backend	Python and Flask
Database	SQLite
Templates	Jinja2 and HTML
Styling	CSS
Date preview	JavaScript


Requirements
- Python 3.10 or newer.
- pip and the Python venv module.
- VS Code or another code editor.
- A web browser.
- Internet access for the initial Flask installation.
Run in Windows PowerShell / VS Code terminal
Extract the ZIP. Open the leave_manager folder containing app.py.
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
Open http://127.0.0.1:5000 in your browser. Keep the terminal open.
To stop the server, press Ctrl+C.
Next time, run only the last command.

macOS/Linux:
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
Demo accounts
Role	Username	Password
Employee	employee1	Employee@123
Employee	employee2	Employee@123
Manager	manager	Manager@123


Each employee begins with 12 days. The database is created automatically.
The manager cannot apply for leave. Employees only see their own history.
Rules and assumptions
- Three failed attempts block a username for 5 minutes, including correct credentials during the block. This duration is an implementation choice because the statement leaves it unspecified. Attempts persist in SQLite across browser sessions.
- From date must be today or later. The server's local date determines today.
- Both endpoints count. Saturdays count. Sundays do not.
- A Sunday-only request has 0 chargeable days and is allowed.
- Date ranges cannot overlap the same employee's Pending or Approved requests, including shared endpoints. Rejected requests do not block dates.
- Pending leave does not reduce balance. Approval checks current balance.
- Insufficient balance leaves the request Pending so the manager may reject it.
- Decisions and balance changes share a transaction. Repeat approvals cannot deduct twice.
- No annual allowance reset is included because no reset policy was specified.
- Seed accounts use hashed passwords. They are local demo credentials.
- app.py handles Python logic. Jinja templates, CSS and JavaScript are separate.
- CSRF tokens protect submitted forms. Logout clears the session.
File structure
leave_manager/
  app.py
  requirements.txt
  README.md
  VIVA.md
  .gitignore
  templates/
    base.html
    login.html
    dashboard.html
  static/
    style.css
    app.js
  leave.db          (created on first run)
  .session_key      (created on first run)
Examiner demonstration
1. Sign in as employee1 and show the initial 12-day balance.
2. Apply for a future Saturday through Monday. It should charge 2 days.
3. Try the same dates again and show the overlap error.
4. Log out, sign in as manager and approve the request.
5. Sign back in as employee1. The balance should be 10 and status Approved.
6. Submit a different future range charging more than 10 days.
7. As manager, approval should be blocked. Reject the request instead.
8. With employee2, enter a wrong password three times. A correct password is blocked until 5 minutes have passed.
9. Log out and try opening /dashboard. It redirects to login.
GitHub submission
Create an empty repository in your own GitHub account. In the project folder:
git init
git add .
git commit -m "Build Flask Leave Manager"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
Replace both placeholders. GitHub may ask you to authenticate.
The .gitignore excludes the virtual environment, database, session key and caches.
LMS checklist
Record the working app on your computer and upload the screen recording, screenshots and presentation.
Suggested screenshots: login, employee balance/history, leave validation error, manager pending queue, approved request with reduced balance.
The provided presentation has 7 slides and can be exported as PPTX from its presentation menu.
