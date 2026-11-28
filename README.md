LeaveFlow — Flask Leave Manager
LeaveFlow is an employee leave management web application built with Python, Flask and SQLite. Employees apply for leave and track their balance. Managers review applications and approve or reject them.
Live Demo and Repository
Resource	Link
Hosted application	Open LeaveFlow
GitHub repository	shivam151124/leave_manager
Local application	localhost:5000


The hosted URL opens the deployed application. The local URL works while the Flask server is running on your computer.
Features
- Separate employee and manager dashboards.
- Username and password login with an error for incorrect credentials.
- Login block for 5 minutes after three failed attempts.
- Protected pages and logout that ends the session.
- An initial allowance of 12 leave days per employee.
- Leave applications with from date, to date and reason.
- Validation for past dates, reversed dates and overlapping leave.
- Automatic leave-day calculation excluding Sundays.
- Manager approval and rejection with a current-balance check.
- Request history showing Pending, Approved and Rejected status.
- Balance deduction on approval with protection against repeated deductions.
- Separate Python logic, HTML templates, CSS and JavaScript.
Technology Stack
Component	Technology
Backend	Python and Flask
Database	SQLite
Templates	HTML and Jinja2
Styling	CSS
Date preview	JavaScript
Hosting	Render
Production server	Gunicorn
Version control	Git and GitHub


System Requirements
- Python 3.10 or newer with pip and venv.
- VS Code or another code editor.
- A web browser.
- Internet access for installing dependencies and using the hosted application.
- Git for cloning the repository or pushing changes.
Run Locally on Windows
Open PowerShell or the VS Code terminal.

Clone the repository and open its folder:
git clone https://github.com/shivam151124/leave_manager.git
cd leave_manager
If you downloaded the ZIP instead, extract it and open the folder containing app.py and requirements.txt.

Create a virtual environment, install dependencies and start Flask:
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
Open http://127.0.0.1:5000 in your browser.

Keep the terminal open while using the application. Press Ctrl+C to stop the server.

For subsequent runs:
.\.venv\Scripts\python.exe app.py
Run Locally on macOS or Linux
git clone https://github.com/shivam151124/leave_manager.git
cd leave_manager
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
Open http://127.0.0.1:5000.
Demo Accounts
Role	Username	Password
Employee	employee1	Employee@123
Employee	employee2	Employee@123
Manager	manager	Manager@123


These credentials are provided for demonstration. Passwords are stored as hashes.

Each employee starts with 12 days when the account is first created. Existing accounts retain their current balance. The database is created automatically.
Employee Workflow
1. Sign in with an employee account.
2. Check the available leave balance and request history.
3. Enter a from date, to date and reason.
4. Submit the application for manager review.
5. Check the updated status after the manager makes a decision.
6. Log out when finished.
Manager Workflow
1. Sign in with the manager account.
2. Review pending applications with employee names and leave days.
3. Approve or reject a pending request.
4. Review previous decisions in the history.
5. Log out when finished.
Manager accounts cannot apply for leave. Employees see only their own request history.
Leave Rules
- The from date must be today or later, using the server's local date.
- The to date must be on or after the from date.
- Both endpoints count when calculating leave days.
- Saturdays count as leave days. Sundays are excluded.
- A Sunday-only request has zero chargeable days and is allowed.
- A request cannot overlap the employee's existing Pending or Approved request, including shared endpoints.
- Rejected applications do not block those dates.
- Pending requests do not reduce the balance.
- Approval checks the employee's current balance.
- If days exceed the balance, approval is blocked and the request remains Pending.
- Approval reduces the balance. Rejection preserves it.
- A database transaction keeps the decision and balance change consistent.
- A reviewed request cannot deduct the balance again.
For example, leave from Saturday through Monday uses 2 leave days.
Login and Session Rules
- Three failed login attempts block a username for 5 minutes.
- Correct credentials remain blocked until the lock expires.
- The 5-minute duration is an implementation choice because the problem statement does not specify it.
- Login attempts are stored in SQLite and survive browser-session changes while that database persists.
- Protected routes check the logged-in user and role.
- CSRF tokens protect form submissions.
- Logout clears the session.
Project Structure
leave_manager/
├── app.py
├── requirements.txt
├── README.md
├── VIVA.md
├── .gitignore
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── employee_dashboard.html
│   └── manager_dashboard.html
├── static/
│   ├── style.css
│   └── app.js
├── leave.db          # Created on first run
└── .session_key      # Created on first run when using the local key file
Hosting on Render
The application link supplied for this deployment is https://leave-manager-y9x0.onrender.com.

To reproduce the deployment:
1. Push the project to GitHub.
2. Ensure requirements.txt includes Flask and Gunicorn.
3. Sign in to Render.
4. Select New → Web Service and connect the leave_manager repository.
5. Choose the main branch and configure the settings below.
6. Add the session-secret environment variable.
7. Deploy and open the URL shown by Render.
Setting	Value
Language	Python 3
Repository	https://github.com/shivam151124/leave_manager
Branch	main
Root Directory	Leave blank when app.py and requirements.txt are at the repository root
Build Command	pip install -r requirements.txt
Start Command	gunicorn app:app --bind 0.0.0.0:$PORT


If the application files are inside a subfolder, set Root Directory to that subfolder.

Add this dependency to requirements.txt if it is missing:
gunicorn
In Render's Environment settings, create LEAVE_SECRET_KEY with a private random value. Generate a value locally:
py -c "import secrets; print(secrets.token_hex(32))"
Copy the generated value into Render. Keep the value private.

The start command assumes app.py exports a Flask object named app and initializes the database when imported by Gunicorn.

For automatic deployments, enable auto-deploy for the linked main branch in Render. Otherwise, trigger a manual deployment after pushing changes.

See Render's Flask deployment documentation.
SQLite Data Persistence on Render
Render's default filesystem is ephemeral. Without persistent storage, SQLite changes are lost when the service restarts or redeploys. This affects requests, balances and login-attempt records.

A persistent disk requires a paid Render service. To preserve SQLite data:
1. Attach a disk with mount path /var/data.
2. Configure the application to read the database location from LEAVE_DATABASE.
3. Set LEAVE_DATABASE to /var/data/leave.db in Render.
If app.py still uses a fixed database path, replace its database setting with:
app.config["DATABASE"] = Path(
    os.environ.get("LEAVE_DATABASE", Path(__file__).with_name("leave.db"))
)
This requires the existing os and Path imports. Commit the change and redeploy. The environment variable takes effect only after the code supports it.

Configure the disk before collecting records you want to retain. Moving to a new database path creates a separate database unless existing data is migrated.

The current deployment's disk configuration has not been verified.

See Render's persistent disk documentation.
Update the GitHub Project
From the project folder:
git add .
git commit -m "Update LeaveFlow"
git push origin main
The .gitignore excludes the virtual environment, database, session key and Python caches.
Demonstration
Use a fresh demo employee or account for which the initial balance is still 12.
1. Sign in as employee1 and show the available balance.
2. Apply for a future Saturday through Monday. The request should use 2 days.
3. Submit the same date range again to demonstrate overlap prevention.
4. Log out and sign in as manager.
5. Approve the request.
6. Sign back in as employee1 and show the Approved status and balance reduced by 2.
7. Submit another non-overlapping range exceeding the remaining balance.
8. As manager, demonstrate blocked approval and then reject the request.
9. With employee2, enter a wrong password three times to show the 5-minute login block.
10. Log out and try opening /dashboard to demonstrate protected access.
LMS Submission Checklist
- GitHub repository link.
- Screenshots of the working application.
- A screen recording of the employee and manager workflows.
- A presentation containing a maximum of 7 slides.
Suggested screenshots include login, employee balance and history, a validation error, the manager review queue and the approved request with the reduced balance.
Project Scope
The application uses seeded demo accounts and an initial 12-day allowance. An annual allowance reset policy is outside the supplied requirements.
Author
Shivam Ganesh Behera
MCA
GitHub profile: shivam151124
