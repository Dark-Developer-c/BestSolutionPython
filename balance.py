from quart import Quart, redirect

app = Quart(__name__)

url = "192.168.42.22"

# Список сайтов для редиректа
sites = [
    f"http://{url}:5001/",
    f"http://{url}:5002/",
    f"http://{url}:5003/",
    f"http://{url}:5004/"
]

# Глобальный счетчик для определения следующего сайта
counter = 0

@app.route("/")
async def redirect_user():
    global counter
    # Получаем сайт для редиректа
    target_site = sites[counter]
    # Обновляем счетчик (по модулю длины списка для цикличности)
    counter = (counter + 1) % len(sites)
    return redirect(target_site)

if __name__ == "__main__":
    app.run()