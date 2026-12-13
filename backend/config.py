# config.py – all the settings of the backend in one place, so we never repeat them in other files.

PORT = 3000                              # the web server listens on port 3000 → the app opens at http://localhost:3000

DB = {                                   # settings used to connect to MySQL
    "host": "localhost",                 # MySQL runs on this same computer
    "port": 3306,                        # 3306 is the default MySQL port (the one shown in XAMPP)
    "user": "root",                      # XAMPP's default MySQL user
    "password": "",                      # XAMPP's default password is empty; write yours here if you set one
    "database": "opportunest",           # the name of our database (created by schema.sql)
}

TOKEN_SECRET = "opportunest-sda-2026-change-me"  # secret key used to sign login tokens; only the server knows it
TOKEN_HOURS = 8                          # a login token stays valid for 8 hours, then the user must log in again
MAX_UPLOAD_MB = 4                        # biggest request body accepted (a 2 MB CV is about 2.7 MB in base64)
