# Leave Manager viva preparation

1. What is Flask?
   A Python framework for building web applications using routes and requests.

2. What is a route?
   A mapping from a URL and HTTP method to a Python view function.

3. Why use POST for login and applying for leave?
   These actions submit data or change state. Form values travel in the request body.

4. What is a session?
   It stores user-specific data between requests. Flask signs its session cookie using a secret key.

5. What does @require_login do?
   It is a custom decorator that checks login and optional role before running a view.

6. How are passwords stored?
   Werkzeug generates password hashes. Login checks the password against the saved hash.

7. How does the login block work?
   SQLite stores failures per username. The third failure sets a lock expiry five minutes ahead.

8. How are Sundays excluded?
   Python weekday() returns 6 for Sunday. count_leave_days counts six days for each full week and checks the remainder.

9. How does overlap checking work?
   Existing start <= new end AND existing end >= new start indicates an overlap. Only Pending and Approved requests count.

10. When is the balance reduced?
    Only during approval, after checking the employee has enough days.

11. Why use a database transaction?
    It commits approval and balance changes together or rolls them back together.

12. What prevents duplicate approval?
    The server checks that the request is still Pending inside a write transaction.

13. What is SQLite?
    A relational database stored in a local file, accessed through Python's sqlite3 module.

14. Why use parameterized SQL?
    Values are passed separately from SQL statements so they are treated as data.

15. What is Jinja?
    Flask's template engine. It renders HTML using data passed from Python.

16. Why keep templates separate?
    It separates presentation from business logic and makes code easier to maintain.

17. What does the context manager do?
    The database() context manager commits successful work, rolls back exceptions and closes the connection.

18. Why is server-side validation necessary?
    Browser fields and JavaScript can be bypassed. Python validates every submitted request.

19. What does logout do?
    session.clear() removes session data, including the user ID.

20. Which Python concepts does this project use?
    Functions, decorators, context managers, conditionals, loops, exceptions, date arithmetic, modules and database operations.
