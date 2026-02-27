import streamlit as st
import sqlite3

# ---------------- DATABASE CONNECTION ----------------
conn = sqlite3.connect("quiz.db", check_same_thread=False)
cursor = conn.cursor()

# ---------------- CREATE TABLES ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT,
    option1 TEXT,
    option2 TEXT,
    option3 TEXT,
    option4 TEXT,
    correct_answer TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    score INTEGER
)
""")

conn.commit()

# ---------------- INSERT 30 PYTHON QUESTIONS ----------------
cursor.execute("SELECT COUNT(*) FROM questions")
if cursor.fetchone()[0] == 0:

    python_questions = [

("What is the correct extension of Python file?", ".py", ".pt", ".python", ".pyt", ".py"),
("Which keyword defines a function?", "function", "define", "def", "fun", "def"),
("Which data type is immutable?", "List", "Set", "Tuple", "Dictionary", "Tuple"),
("Which operator is exponentiation?", "^", "**", "%", "//", "**"),
("Which function takes user input?", "get()", "scan()", "input()", "read()", "input()"),
("Which keyword is used for loop?", "repeat", "loop", "for", "iterate", "for"),
("Which is Python web framework?", "Laravel", "React", "Django", "Spring", "Django"),
("Which method adds item to list?", "add()", "append()", "push()", "insert()", "append()"),
("Which symbol is comment?", "//", "#", "/* */", "<!-- -->", "#"),
("Which function prints output?", "echo()", "display()", "print()", "show()", "print()"),
("Which keyword handles exception?", "error", "try", "catch", "final", "try"),
("Which is unordered collection?", "List", "Tuple", "Set", "String", "Set"),
("len('Python') returns?", "5", "6", "7", "Error", "6"),
("Keyword to create class?", "define", "class", "object", "struct", "class"),
("Floor division operator?", "/", "//", "%", "**", "//"),
("Which is mutable?", "Tuple", "String", "List", "Integer", "List"),
("Remove last element from list?", "remove()", "delete()", "pop()", "clear()", "pop()"),
("Convert string to integer?", "str()", "int()", "float()", "chr()", "int()"),
("Which stores key-value pairs?", "List", "Tuple", "Dictionary", "Set", "Dictionary"),
("Exit loop keyword?", "stop", "break", "exit", "return", "break"),
("Math functions module?", "os", "random", "math", "sys", "math"),
("Equality operator?", "=", "==", "!=", "equals", "=="),
("Lowercase method?", "down()", "small()", "lower()", "case()", "lower()"),
("Boolean data type?", "int", "bool", "str", "binary", "bool"),
("Generate number range?", "list()", "range()", "loop()", "numbers()", "range()"),
("Conditional keyword?", "when", "if", "check", "condition", "if"),
("Open file function?", "file()", "open()", "read()", "write()", "open()"),
("Sort list permanently?", "sorted()", "order()", "sort()", "arrange()", "sort()"),
("OS module name?", "math", "sys", "os", "time", "os"),
("Multiple exception handling uses?", "multi except", "try multi", "multiple except blocks", "except()", "multiple except blocks")

    ]

    cursor.executemany("""
        INSERT INTO questions
        (question, option1, option2, option3, option4, correct_answer)
        VALUES (?, ?, ?, ?, ?, ?)
    """, python_questions)

    conn.commit()

# ---------------- UI ----------------
st.title("🐍 Professional Python Quiz System")

role = st.sidebar.selectbox("Select Role", ["Admin", "Student"])

# =====================================================
# ADMIN PANEL (UNCHANGED STRUCTURE)
# =====================================================
if role == "Admin":

    st.sidebar.subheader("Admin Login")
    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")

    if username == "admin" and password == "admin123":

        st.success("Login Successful ✅")

        menu = st.selectbox("Select Option",
                            ["Add Question", "View Questions", "Leaderboard"])

        if menu == "Add Question":

            with st.form("add_form", clear_on_submit=True):
                q = st.text_area("Question")
                o1 = st.text_input("Option 1")
                o2 = st.text_input("Option 2")
                o3 = st.text_input("Option 3")
                o4 = st.text_input("Option 4")
                correct = st.selectbox("Correct Answer", [o1, o2, o3, o4])
                submit = st.form_submit_button("Add Question")

                if submit:
                    if q and o1 and o2 and o3 and o4:
                        cursor.execute("""
                            INSERT INTO questions
                            (question, option1, option2, option3, option4, correct_answer)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (q, o1, o2, o3, o4, correct))
                        conn.commit()
                        st.success("Question Added Successfully!")

        elif menu == "View Questions":

            cursor.execute("SELECT * FROM questions")
            rows = cursor.fetchall()

            for row in rows:
                st.write(f"Q{row[0]}: {row[1]}")
                st.write("A)", row[2])
                st.write("B)", row[3])
                st.write("C)", row[4])
                st.write("D)", row[5])
                st.write("Correct:", row[6])
                st.markdown("---")

        elif menu == "Leaderboard":

            cursor.execute("SELECT student_name, score FROM results ORDER BY score DESC")
            results = cursor.fetchall()

            for r in results:
                st.write(f"{r[0]} - {r[1]}")

    else:
        st.warning("Enter correct admin credentials")

# =====================================================
# STUDENT PANEL
# =====================================================
elif role == "Student":

    st.subheader("📝 Attempt Python Quiz")
    student_name = st.text_input("Enter Your Name")

    if student_name:

        cursor.execute("SELECT * FROM questions")
        questions = cursor.fetchall()

        with st.form("quiz_form"):

            answers = []
            unanswered = False

            for q in questions:
                st.write(f"{q[0]}. {q[1]}")

                ans = st.radio(
                    "Select Answer",
                    [q[2], q[3], q[4], q[5]],
                    index=None,
                    key=f"q_{q[0]}"
                )

                if ans is None:
                    unanswered = True

                answers.append((q, ans))
                st.markdown("---")

            submit = st.form_submit_button("Submit Quiz")

            if submit:

                if unanswered:
                    st.error("⚠ All questions are compulsory!")
                else:
                    score = 0
                    st.subheader("📊 Result Summary")

                    for q, selected in answers:
                        correct = q[6]

                        if selected == correct:
                            score += 1
                            st.success(f"Q{q[0]} Correct ✅")
                        else:
                            st.error(f"Q{q[0]} Wrong ❌")
                            st.info(f"Correct Answer: {correct}")

                        st.markdown("---")

                    cursor.execute("""
                        INSERT INTO results (student_name, score)
                        VALUES (?, ?)
                    """, (student_name, score))
                    conn.commit()

                    st.success(f"🎯 {student_name}, Final Score: {score}/{len(questions)}")