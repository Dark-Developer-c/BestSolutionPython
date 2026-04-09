from quart import Quart, render_template, request, session, redirect, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import aiosqlite
import secrets
import multiprocessing
import os
import json
from datetime import datetime
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TASKS = {
    1:{
        "image": "medium1.png",
        "starter_code": "def task_1(nums):\n    #удачи)",
        "func_name": "task_1",
        "description": "1.  На вход дается список. Напишите функцию, которая будет возвращать список из уникальных элементов в отсортированном виде (сортировка по убыванию). Если на вход дается пустой кортеж, то верните -1",
        "points": 5,
        "tests": [
            {"args": ([2, 1, 1, 34, 4, 2, 1],), "expected": [34, 4, 2, 1]},
            {"args": ([0, 0, 0, 0, 0],), "expected": [0]},
            {"args": ([],), "expected": -1},
            {"args": ([1, 2, 3, 3, 2, 1],), "expected": [3, 2, 1]},
            {"args": ([-1, -2, -1, 0, 1, 2],), "expected":[2, 1, 0, -1, -2]},
        ]
    },
    2: {
        "image": "medium2.png",
        "starter_code": "def task_2(nums):\n    #удачи)",
        "func_name": "task_2",
        "description": """2.  На вход дается список чисел, длина списка не меньше трех. Верните произведение трех наименьших элементов списка.
Пример: Вход [2, 1, 4, 5, 2, 6]
Выход: 4
Пояснение: Три наименьших элемента списка 1, 2, 2. Их произведение равно 4
""",
        "points": 5,
        "tests": [
            {"args": ([2, 1, 0, 1, 3],), "expected": 0},
            {"args": ([0, -2, -1, 0, 3, 4],), "expected": 0},
            {"args": ([-2, -4, -1],), "expected": -8},
            {"args": ([4, -3, 1, -1],), "expected": 3},
            {"args": ([1, 1, 1, 1, 1, 1,1, 1],), "expected":1},
        ]
    },
    3: {
        "image": "medium3.png",
        "starter_code": "def task_3(nums):\n    #удачи)",
        "func_name": "task_3",
        "description": """3.  На вход дается список положительных чисел. Длина списка не менее 3. Посчитайте сумму чисел, находящихся в начале, в конце и в середине. Если в середине несколько чисел, выберите наименьший из них.
Пример: [1, 2, 3, 4, 5]
Выход: 9
Пояснение: В данном списке на 3 не делятся 1, 2, 4, 5. Их сумма составляет 12
""",
        "points": 5,
        "tests": [
            {"args": ([0, 1, 6, 2],), "expected": 3},
            {"args": ([3, 6, 15, 9, 27],), "expected": 45},
            {"args": ([1, 2, 3, 4, 5, 6, 7, 8, 9],), "expected": 15},
            {"args": ([3, 0, 3, 3, 1],), "expected": 7},
            {"args": ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10],), "expected":16},
        ]
    },
    4:{
        "image": "medium4.png",
        "starter_code": "def task_4(text):\n    #удачи)",
        "func_name": "task_4",
        "description": """4.  На вход дается слово (русский язык). Уберите из этого слова все гласные буквы
Пример: “Программирование”
Выход: Пргрммрвн
""",
        "points": 5,
        "tests": [
            {"args": ("Анализ",), "expected": 'нлз'},
            {"args": ("эксплуатация",), "expected": 'ксплтц'},
            {"args": ("камыш",), "expected": 'кмш'},
            {"args": ("пересдача",), "expected": 'прсдч'},
            {"args": ("лампа",), "expected":'лмп'},
        ]
    },
    5:{
        "image": "medium5.png",
        "starter_code": "def task_5(text):\n    #удачи)",
        "func_name": "task_5",
        "description": """5.  На вход дается предложение (русский язык). Найдите в этом предложении букву, которая встречается большее число раз и верните число сколько раз оно встречается. Если дана пустая строка то верните 0.
Пример: “Шла Саша по шоссе и сосала сушку!”
Выход: 6
Пояснение: В этом предложении чаще всего встречается буква ‘c’. Она встречается 6 раз
""",
        "points": 5,
        "tests": [
            {"args": ("Мне нравятся пары по питону!",), "expected": 3},
            {"args": ("Вот что мне нравится в чтении: одна-единственная деталька в повествовании заставляет взяться за другую книгу, а крохотная деталька в ней — за третью... Бесконечная геометрическая прогрессия, рожденная погоней за удовольствием.",), "expected": 19},
            {"args": ("",), "expected": 0},
            {"args": ("Нет ничего страшного в том, что ты провалишь экзамен",), "expected": 6},
            {"args": ("её",), "expected":1},
        ]
    },
    6:{
        "image": "medium6.png",
        "starter_code": "def task_6(nums):\n    #удачи)",
        "func_name": "task_6",
        "description": """6.  На вход дается список чисел. Длина списка не менее 2. Найдите максимальное произведение двух чисел, идущих подряд
Пример: [1, 2, 3, 1, -1, 2, 3,5]
Выход: 15
Пояснение: Максимальное произведение подряд идущих чисел это 3*5=15
""",
        "points": 5,
        "tests": [
            {"args": ([1, 2, 1, 2, 3, 3, 1],), "expected": 9},
            {"args": ([-2, 3, 5, -4, 4],), "expected": 15},
            {"args": ([-1, -2, 0, 1, 1],), "expected": 2},
            {"args": ([-4, 3, 3, 5, -8, 6,6,6,6],), "expected": 36},
            {"args": ([10, -100, 100, -10, -10],), "expected":100},
        ]
    },
    7:{
        "image": "medium7.png",
        "starter_code": "def task_7(num):\n    #удачи)",
        "func_name": "task_7",
        "description": """7.  Дано целое число num. Необходимо многократно складывать все его цифры до тех пор, пока результат не будет состоять только из одной цифры, после чего вернуть результат.
Пример: 38
Выход: 2
Пояснение Процесс выглядит следующим образом:
38 --> 3 + 8 --> 11
11 --> 1 + 1 --> 2
Поскольку число 2 состоит всего из одной цифры, верните его.
""",
        "points": 5,
        "tests": [
            {"args": (1011,), "expected": 3},
            {"args": (5995,), "expected": 1},
            {"args": (9,), "expected": 9},
            {"args": (0,), "expected": 0},
            {"args": (12345678998765432199,), "expected":9},
        ]
    }

}


appp = Quart(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

appp.secret_key = secrets.token_hex(32)

DB_PATH = os.path.join(BASE_DIR, "bpp.db")
FORBIDDEN_WORDS = ['import', 'exec', 'eval', 'sys', 'subprocess', 'open', 'write', 'with', 'while True', 'input', "__"]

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

def run_with_timeout(code: str, func_name: str, args: tuple, timeout: int = 3):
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

def format_hhmmss_from_seconds(sec: int) -> str:
    if sec is None:
        sec = 0
    sec = int(sec)
    if sec < 0:
        sec = 0
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}"

def parse_isoutc(s: str):
    if not s:
        return None
    if s.endswith("Z"):
        s = s[:-1]
    return datetime.fromisoformat(s)

async def create_tables():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                userToken TEXT PRIMARY KEY NOT NULL,
                userName TEXT NOT NULL,
                userPassword TEXT NOT NULL,
                userPoints INTEGER DEFAULT 0,
                userRole TEXT DEFAULT 'user'
            )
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
        # добавим таблицы для турнира
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tournament (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                start_time TEXT,
                is_running INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                userToken TEXT,
                finish_time TEXT,
                is_ready INTEGER DEFAULT 0,
                FOREIGN KEY(userToken) REFERENCES users(userToken)
            )
        """)
        await db.commit()

        async with db.execute("PRAGMA table_info(users);") as cur:
            cols = await cur.fetchall()
            col_names = [c[1] for c in cols]
        if 'userReadyStatus' not in col_names:
            await db.execute("ALTER TABLE users ADD COLUMN userReadyStatus INTEGER DEFAULT 0;")
        if 'userTime' not in col_names:
            await db.execute("ALTER TABLE users ADD COLUMN userTime INTEGER DEFAULT 0;")
        await db.commit()

@appp.before_serving
async def startup():
    await create_tables()

@appp.route("/task/<int:task_id>", methods=["GET", "POST"])
async def dynamic_task(task_id):
    if "userToken" not in session:
        return redirect(url_for("login"))
    task = TASKS.get(task_id)
    if not task:
        return "Task not found", 404

    output = ""
    code = task["starter_code"]
    description = task["description"]
    image_path = url_for("static", filename=task["image"])

    if request.method == "POST":
        form = await request.form
        code_input = form.get("code", "")
        code = code_input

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
                        f"❌ args={args} | got={result}"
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
                            # берем количество баллов за задачу
                            points = task.get("points", 1)

                            await db.execute(
                                "UPDATE users SET userPoints = userPoints + ? WHERE userToken = ?",
                                (points, token)
                            )
                            await db.commit()
                            output += f"\n\n🏆 All tests passed! {points} point(s) awarded."
                            code = task["starter_code"] 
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
        role="user",
        task=description
    )

@appp.route("/")
async def index():
    return redirect(url_for("register"))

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
        password = form.get("password")

        if not (name and password):
            return await render_template("register.html", error="Заполните все поля")

        hashed = generate_password_hash(password)
        token = secrets.token_hex(16)

        async with aiosqlite.connect(DB_PATH) as db:
            try:
                await db.execute(
                    "INSERT INTO users (userToken, userName, userPassword) VALUES (?, ?, ?)",
                    (token, name, hashed)
                )
                await db.commit()
            except:
                return await render_template("register.html", error="Login уже используется")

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

# ---------- API турнира (добавлено) ----------
@appp.route("/api/start_tournament", methods=["POST"])
async def start_tournament():
    # start_time in UTC with trailing Z so client parses as UTC
    now_dt = datetime.utcnow().replace(microsecond=0)
    now_str = now_dt.isoformat() + "Z"
    async with aiosqlite.connect(DB_PATH) as db:
        # очищаем старые записи турнира (храним только последнюю)
        await db.execute("DELETE FROM tournament;")
        await db.execute("INSERT INTO tournament(start_time, is_running) VALUES (?, ?)", (now_str, 1))
        # сброс результатов и статусов пользователей
        await db.execute("DELETE FROM user_results;")
        await db.execute("UPDATE users SET userReadyStatus = 0, userTime = 0;")
        await db.commit()
    return jsonify({"status": "started", "start_time": now_str})

@appp.route("/api/stop_tournament", methods=["POST"])
async def stop_tournament():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE tournament SET is_running = 0;")
        await db.commit()
    return jsonify({"status": "stopped"})

@appp.route("/api/reset_tournament", methods=["POST"])
async def reset_tournament():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM tournament;")
        await db.execute("DELETE FROM user_results;")
        await db.execute("UPDATE users SET userReadyStatus = 0, userTime = 0;")
        await db.commit()
    return jsonify({"status": "reset"})

@appp.route("/api/tournament_status", methods=["GET"])
async def tournament_status():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT start_time, is_running FROM tournament LIMIT 1") as cur:
            row = await cur.fetchone()
            if row:
                return jsonify({"start_time": row[0], "is_running": bool(row[1])})
    return jsonify({"is_running": False})

@appp.route("/api/finish_task", methods=["POST"])
async def finish_task():
    token = session.get("userToken")
    if not token:
        return jsonify({"error": "Не авторизован"}), 401

    # check user exists
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT userToken FROM users WHERE userToken = ?", (token,)) as cur:
            row = await cur.fetchone()
            if not row:
                return jsonify({"error": "Пользователь не найден"}), 404

        # берем старт турнира
        async with db.execute("SELECT start_time, is_running FROM tournament LIMIT 1") as cur:
            row = await cur.fetchone()
            if not row or not row[1]:
                return jsonify({"error": "Турнир не запущен"}), 400
            start_time_str = row[0]

        # parse start and compute elapsed seconds
        start_dt = parse_isoutc(start_time_str)
        if start_dt is None:
            elapsed_sec = 0
        else:
            elapsed_sec = int((datetime.utcnow() - start_dt).total_seconds())
            if elapsed_sec < 0:
                elapsed_sec = 0

        now_dt = datetime.utcnow().replace(microsecond=0)
        now_str = now_dt.isoformat() + "Z"

        # upsert into user_results (по userToken)
        async with db.execute("SELECT id FROM user_results WHERE userToken = ?", (token,)) as cur2:
            existing = await cur2.fetchone()

        if existing:
            await db.execute(
                "UPDATE user_results SET finish_time = ?, is_ready = 1 WHERE id = ?",
                (now_str, existing[0])
            )
        else:
            await db.execute(
                "INSERT INTO user_results(userToken, finish_time, is_ready) VALUES (?, ?, ?)",
                (token, now_str, 1)
            )

        # обновляем основную таблицу users (чтобы удобно читать в админке)
        await db.execute(
            "UPDATE users SET userReadyStatus = 1, userTime = ? WHERE userToken = ?",
            (elapsed_sec, token)
        )
        await db.commit()

    return jsonify({
        "status": "done",
        "finish_time": now_str,
        "elapsed_seconds": elapsed_sec,
        "elapsed_str": format_hhmmss_from_seconds(elapsed_sec)
    })

@appp.route("/api/my_status", methods=["GET"])
async def my_status():
    token = session.get("userToken")
    if not token:
        return jsonify({"error": "Не авторизован"}), 401
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT userReadyStatus, userTime FROM users WHERE userToken = ?", (token,)) as cur:
            row = await cur.fetchone()
            if not row:
                return jsonify({"error": "Пользователь не найден"}), 404
            ready, ut = row
            return jsonify({"is_ready": bool(ready), "user_time_seconds": int(ut) if ut is not None else 0, "user_time_str": format_hhmmss_from_seconds(int(ut) if ut is not None else 0)})

# ---------- ADMIN PANEL TEMPLATE ----------
@appp.route("/admin/tournament")
async def admin_tournament():
    if "userToken" not in session:
        return redirect(url_for("login"))

    # можно проверять роль, когда появится система ролей
    # userRole = session.get("role")

    return await render_template("admin.html")

@appp.route("/api/admin/tournament_users")
async def api_admin_tournament_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT u.userName, u.userReadyStatus, u.userTime, r.finish_time
            FROM users u
            LEFT JOIN user_results r 
            ON r.userToken = u.userToken
            ORDER BY u.userName ASC
        """) as cur:
            rows = await cur.fetchall()

    users = []
    for name, ready, tsec, finish in rows:
        users.append({
            "name": name,
            "ready": bool(ready),
            "time_str": format_hhmmss_from_seconds(tsec),
            "finish_time": finish
        })

    return jsonify({"users": users})

@appp.route("/api/my_results")
async def api_my_results():
    token = session.get("userToken")
    if not token:
        return jsonify({"error": "Не авторизован"}), 401

    async with aiosqlite.connect(DB_PATH) as db:
        # базовая инфа о пользователе
        async with db.execute("""
            SELECT userName, userPoints, userReadyStatus, userTime
            FROM users
            WHERE userToken = ?
        """, (token,)) as cur:
            user = await cur.fetchone()

        if not user:
            return jsonify({"error": "Пользователь не найден"}), 404

        name, points, ready, user_time = user

        # решённые задачи
        async with db.execute("""
            SELECT taskNumber
            FROM user_tasks
            WHERE userToken = ? AND taskCompleted = 1
            ORDER BY taskNumber
        """, (token,)) as cur:
            tasks = [row[0] for row in await cur.fetchall()]

    return jsonify({
        "name": name,
        "points": points,
        "is_ready": bool(ready),
        "user_time_seconds": user_time,
        "user_time_str": format_hhmmss_from_seconds(user_time),
        "solved_tasks": tasks
    })


@appp.route("/my_results")
async def my_results():
    if "userToken" not in session:
        return redirect(url_for("login"))
    return await render_template("my_results.html")


@appp.errorhandler(404)
async def page_not_found(e):
    return await render_template("404.html"), 404

if __name__ == "__main__":
    multiprocessing.set_start_method("spawn")
    appp.run(host="0.0.0.0", port=80)