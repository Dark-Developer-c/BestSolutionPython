from quart import Quart, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import aiosqlite
import secrets
import multiprocessing
import os
import json

# Определяем базовую директорию
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TASKS = {
    1: {
        "image": "easy1.png",
        "starter_code": "def task_1(a, b, c):\n    return a + b + c",
        "func_name": "task_1",

        # список тест-кейсов (args, expected)
        "tests": [
            {"args": (3, 2, 1), "expected": 6},
            {"args": (10, 5, 5), "expected": 20},
            {"args": (0, 0, 0), "expected": 0},
        ]
    },

    2: {
        "image": "easy2.png",
        "starter_code": "def task_2(txt):\n    return len(txt)",
        "func_name": "task_2",

        "tests": [
            {"args": ("Hello",), "expected": 5},
            {"args": ("Akkonit",), "expected": 7},
            {"args": ("",), "expected": 0},
        ]
    }
}



# Явно указываем папки для шаблонов и статики
appp = Quart(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

appp.secret_key = secrets.token_hex(32)

DB_PATH = os.path.join(BASE_DIR, "bpp.db")
FORBIDDEN_WORDS = ['import', 'exec', 'eval', 'os', 'sys', 'subprocess', 'open', 'write', 'with', 'while True', 'input', "__"]


def contains_forbidden_words(code):
    return any(word in code for word in FORBIDDEN_WORDS)


def execute_user_code(code: str, func_name: str, args, queue: multiprocessing.Queue):
    try:
        exec_globals = {}
        exec(code, exec_globals)

        if func_name not in exec_globals:
            queue.put((None, f"Function '{func_name}' not found"))
            return

        func = exec_globals[func_name]

        result = func(*args)
        queue.put((result, None))

    except Exception as e:
        queue.put((None, str(e)))



def run_with_timeout(code: str, func_name: str, args: tuple, timeout: int = 5):
    queue = multiprocessing.Queue()
    process = multiprocessing.Process(target=execute_user_code, args=(code, func_name, args, queue))
    process.daemon = True
    process.start()
    process.join(timeout)

    if process.is_alive():
        process.terminate()
        process.join()
        return None, "Timeout"

    if not queue.empty():
        return queue.get()

    return None, "No output returned"



async def create_tables():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                userToken TEXT PRIMARY KEY NOT NULL,
                userName TEXT NOT NULL,
                userMail TEXT NOT NULL,
                userPassword TEXT NOT NULL,
                userPoints INTEGER DEFAULT 0,
                userRole TEXT DEFAULT 'user')
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_tasks (
                userToken TEXT NOT NULL,
                taskNumber INTEGER NOT NULL,
                taskCompleted BOOLEAN NOT NULL DEFAULT FALSE,
                PRIMARY KEY (userToken, taskNumber),
                FOREIGN KEY (userToken) REFERENCES users(userToken)
            )
        """)
        await db.commit()


@appp.before_serving
async def startup():
    await create_tables()



@appp.route("/task/<int:task_id>", methods=["GET", "POST"])
async def dynamic_task(task_id):
    task = TASKS.get(task_id)
    if not task:
        return "Task not found", 404

    output = ""
    code = task["starter_code"]
    image_path = url_for("static", filename=task["image"])

    if request.method == "POST":
        form = await request.form
        code_input = form.get("code", "")

        # проверки на запретные команды
        if contains_forbidden_words(code_input):
            output = "Error: Forbidden command detected."
        else:
            all_tests_passed = True
            results_output = []

            for test_case in task["tests"]:
                args = test_case["args"]
                expected = test_case["expected"]

                result, error = run_with_timeout(
                    code_input,
                    task["func_name"],
                    args
                )

                if error:
                    all_tests_passed = False
                    results_output.append(f"❌ Error on args {args}: {error}")
                    continue

                if result != expected:
                    all_tests_passed = False
                    results_output.append(
                        f"❌ args={args} | expected={expected}, got={result}"
                    )
                else:
                    results_output.append(
                        f"✅ args={args} | result OK ({result})"
                    )

            output = "\n".join(results_output)

            # начисление баллов
            if all_tests_passed:
                token = session.get("userToken")
                if not token:
                    output += "\n\nLogin required to earn points."
                else:
                    async with aiosqlite.connect(DB_PATH) as db:
                        await db.execute(
                            "INSERT OR IGNORE INTO user_tasks (userToken, taskNumber) VALUES (?, ?)",
                            (token, task_id)
                        )
                        cursor = await db.execute("""
                            UPDATE user_tasks SET taskCompleted = 1
                            WHERE userToken = ? AND taskNumber = ? AND taskCompleted = 0
                        """, (token, task_id))

                        if cursor.rowcount:
                            await db.execute(
                                "UPDATE users SET userPoints = userPoints + 1 WHERE userToken = ?",
                                (token,)
                            )
                            await db.commit()
                            output += "\n\n🏆 All tests passed! 1 point awarded."
                        else:
                            output += "\n\nAlready solved earlier."

    return await render_template(
        "task.html",
        code=code,
        output=output,
        nextLink=f"/task/{task_id + 1}",
        image=image_path,
        name=session.get("userName", "Unknown"),
        mail="hidden",
        password="hidden",
        points=0,
        role="user"
    )

@appp.route("/")
async def index():
    return redirect(url_for("login"))

@appp.route("/app")
async def main():
    if "userToken" not in session:
        return redirect(url_for("login"))
    return await render_template("main.html")

@appp.route("/leaderboard")
async def leaderboard():
    if "userToken" not in session:
        return redirect(url_for("login"))
    return await render_template("leaderboard.html")

@appp.route("/register", methods=["GET", "POST"])
async def register():
    if request.method == "POST":
        form = await request.form
        name = form.get("name")
        mail = form.get("mail")
        password = form.get("password")

        if not (name and mail and password):
            return await render_template("register.html", error="Заполните все поля")

        hashed = generate_password_hash(password)
        token = secrets.token_hex(16)

        async with aiosqlite.connect(DB_PATH) as db:
            try:
                await db.execute(
                    "INSERT INTO users (userToken, userName, userMail, userPassword) VALUES (?, ?, ?, ?)",
                    (token, name, mail, hashed)
                )
                await db.commit()
            except:
                return await render_template("register.html", error="Email уже используется")

        session["userToken"] = token
        session["userName"] = name
        return redirect(url_for("main"))

    return await render_template("register.html")

@appp.route("/login", methods=["GET", "POST"])
async def login():
    if request.method == "POST":
        form = await request.form
        name = form.get("name")          # <-- ЛОГИНИМСЯ ПО ИМЕНИ
        password = form.get("password")

        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(
                "SELECT userToken, userName, userPassword FROM users WHERE userName = ?",
                (name,)
            )
            user = await cursor.fetchone()

        if not user:
            return await render_template("login.html", error="Пользователь не найден")

        token, username, hashed = user
        if not check_password_hash(hashed, password):
            return await render_template("login.html", error="Неверный пароль")

        session["userToken"] = token
        session["userName"] = username
        return redirect(url_for("main"))

    return await render_template("login.html")


@appp.route("/api/leaderboard")
async def api_leaderboard():
    """Возвращает JSON с участниками и их очками"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT userName, userPoints FROM users ORDER BY userPoints DESC"
        )
        rows = await cursor.fetchall()
    
    # Формируем список для фронтенда с уникальными иконками для каждого
    icons = ['fa-user', 'fa-star', 'fa-diamond', 'fa-crown', 'fa-ghost', 'fa-robot', 'fa-heart', 'fa-bolt']
    players = []
    for i, row in enumerate(rows):
        players.append({
            "name": row[0],
            "points": row[1],
            "icon": icons[i % len(icons)]
        })
    
    return json.dumps(players)

@appp.route("/logout")
async def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    multiprocessing.set_start_method("spawn")  # нужно для Windows
    appp.run(host='0.0.0.0', port=5000)
