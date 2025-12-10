import sqlite3

DB_PATH = r"C:\Users\adity\Desktop\mentor assignments\texttosql-vanna\data\company_two_tables.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript(
    """
    DROP TABLE IF EXISTS employees;
    DROP TABLE IF EXISTS departments;

    CREATE TABLE departments (
        dept_id          INTEGER PRIMARY KEY,
        dept_code        TEXT NOT NULL,
        dept_name        TEXT NOT NULL,
        location_city    TEXT NOT NULL,
        location_country TEXT NOT NULL,
        floor_number     INTEGER NOT NULL,
        headcount_planned INTEGER NOT NULL,
        budget_annual    REAL NOT NULL,
        is_tech          INTEGER NOT NULL, -- 1 = tech, 0 = non-tech
        created_at       DATE NOT NULL
    );

    CREATE TABLE employees (
        emp_id          INTEGER PRIMARY KEY,
        employee_code   TEXT NOT NULL,
        first_name      TEXT NOT NULL,
        last_name       TEXT NOT NULL,
        email           TEXT NOT NULL,
        job_title       TEXT NOT NULL,
        salary          REAL NOT NULL,
        hire_date       DATE NOT NULL,
        dept_id         INTEGER NOT NULL,
        employment_type TEXT NOT NULL,
        FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
    );
    """
)

departments = [
    (1,  "ENG",  "Engineering",      "Bangalore", "India", 5,  50,  20000000, 1, "2020-01-01"),
    (2,  "SLS",  "Sales",            "Mumbai",    "India", 9,  40,  15000000, 0, "2020-01-01"),
    (3,  "HR",   "Human Resources",  "Delhi",     "India", 3,  15,  5000000,  0, "2020-01-01"),
    (4,  "FIN",  "Finance",          "Pune",      "India", 4,  20,  8000000,  0, "2020-01-01"),
    (5,  "ITS",  "IT Support",       "Bangalore", "India", 2,  25,  6000000,  1, "2020-01-01"),
    (6,  "MKT",  "Marketing",        "Mumbai",    "India", 7,  30,  9000000,  0, "2020-01-01"),
    (7,  "OPS",  "Operations",       "Chennai",   "India", 6,  35,  10000000, 0, "2020-01-01"),
    (8,  "RND",  "R&D",              "Hyderabad", "India", 10, 20,  18000000, 1, "2021-04-01"),
    (9,  "CS",   "Customer Success", "Delhi",     "India", 8,  22,  7000000,  0, "2021-04-01"),
    (10, "ADM",  "Administration",   "Pune",      "India", 1,  10,  3000000,  0, "2021-04-01"),
    (11, "LGL",  "Legal",            "Mumbai",    "India", 11, 8,   4000000,  0, "2021-07-01"),
    (12, "SEC",  "Security",         "Bangalore", "India", 0,  12,  3500000,  0, "2021-07-01"),
    (13, "QA",   "Quality Assurance","Hyderabad", "India", 6,  18,  6500000,  1, "2022-01-01"),
    (14, "DS",   "Data Science",     "Bangalore", "India", 9,  15,  12000000, 1, "2022-01-01"),
    (15, "ANL",  "Analytics",        "Pune",      "India", 8,  14,  9000000,  1, "2022-01-01"),
    (16, "PR",   "Public Relations", "Mumbai",    "India", 7,  10,  4500000,  0, "2022-06-01"),
    (17, "BNG",  "Business Engg",    "Bangalore", "India", 5,  16,  11000000, 1, "2022-06-01"),
    (18, "TRN",  "Training",         "Delhi",     "India", 3,  12,  4000000,  0, "2023-01-01"),
    (19, "PMO",  "PMO",              "Chennai",   "India", 4,  9,   5500000,  0, "2023-01-01"),
    (20, "INT",  "Innovation",       "Hyderabad", "India", 10, 8,   13000000, 1, "2023-01-01"),
]

cur.executemany(
    """
    INSERT INTO departments (
        dept_id, dept_code, dept_name, location_city, location_country,
        floor_number, headcount_planned, budget_annual, is_tech, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    departments,
)

employees = [
    (1001, "EMP1001", "Aarav",   "Sharma",  "aarav.sharma@example.com",  "Senior Engineer",       1800000, "2020-01-15", 1,  "Full-Time"),
    (1002, "EMP1002", "Diya",    "Patel",   "diya.patel@example.com",   "Data Engineer",         1500000, "2021-07-01",  1,  "Full-Time"),
    (1003, "EMP1003", "Kabir",   "Rao",     "kabir.rao@example.com",    "Sales Manager",         1400000, "2019-11-20",  2,  "Full-Time"),
    (1004, "EMP1004", "Neha",    "Verma",   "neha.verma@example.com",   "HR Executive",          900000,  "2022-03-10",  3,  "Full-Time"),
    (1005, "EMP1005", "Rohan",   "Mehta",   "rohan.mehta@example.com",  "Support Engineer",      1100000, "2020-06-05",  5,  "Full-Time"),
    (1006, "EMP1006", "Isha",    "Gupta",   "isha.gupta@example.com",   "Accountant",            1200000, "2021-02-18",  4,  "Full-Time"),
    (1007, "EMP1007", "Arjun",   "Singh",   "arjun.singh@example.com",  "Principal Engineer",    2200000, "2018-09-01",  1,  "Full-Time"),
    (1008, "EMP1008", "Meera",   "Iyer",    "meera.iyer@example.com",   "Sales Executive",       800000,  "2022-01-25",  2,  "Full-Time"),
    (1009, "EMP1009", "Vikram",  "Kulkarni","vikram.k@example.com",     "Marketing Lead",        1300000, "2020-05-15",  6,  "Full-Time"),
    (1010, "EMP1010", "Sara",    "Ali",     "sara.ali@example.com",     "Operations Manager",    1500000, "2019-08-30",  7,  "Full-Time"),
    (1011, "EMP1011", "Nikhil",  "Jain",    "nikhil.jain@example.com",  "Data Scientist",        2000000, "2021-09-10", 14,  "Full-Time"),
    (1012, "EMP1012", "Ananya",  "Mukherjee","ananya.m@example.com",    "ML Engineer",           1900000, "2022-02-14", 14,  "Full-Time"),
    (1013, "EMP1013", "Rahul",   "Saxena",  "rahul.saxena@example.com", "Quality Analyst",       1000000, "2021-01-05",  13, "Full-Time"),
    (1014, "EMP1014", "Pooja",   "Nair",    "pooja.nair@example.com",   "Customer Success Rep",  850000,  "2023-03-01",  9,  "Full-Time"),
    (1015, "EMP1015", "Siddharth","Menon",  "sid.menon@example.com",    "Business Analyst",      1300000, "2020-10-10", 15,  "Full-Time"),
    (1016, "EMP1016", "Kiran",   "Joshi",   "kiran.joshi@example.com",  "Security Specialist",   950000,  "2022-07-07",  12, "Full-Time"),
    (1017, "EMP1017", "Tanya",   "Roy",     "tanya.roy@example.com",    "PR Executive",          900000,  "2021-11-11",  16, "Full-Time"),
    (1018, "EMP1018", "Aditya",  "Dey",   "aditya.dey@example.com", "Gen-AI Engineer",    1100000, "2022-04-04",  7,  "Full-Time"),
    (1019, "EMP1019", "Khushi",     "Dinkar",   "dinkar.khushi@example.com",    "Training Coordinator",  800000,  "2023-01-15",  18, "Full-Time"),
    (1020, "EMP1020", "Omkar",   "Kulkarni","omkar.k@example.com",      "Innovation Lead",       2100000, "2023-02-20",  20, "Full-Time"),
]

cur.executemany(
    """
    INSERT INTO employees (
        emp_id, employee_code, first_name, last_name, email,
        job_title, salary, hire_date, dept_id, employment_type
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    employees,
)

conn.commit()
conn.close()
print(f"Created {DB_PATH} with 2 tables, 10 columns each, and 20 rows per table.")
