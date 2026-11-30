
import { api } from "./api.js";

// Авторизация пользователя
async function login() {

    // Получаем данные формы
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {

        // Отправляем запрос на сервер
        const response = await api("/auth/login", {
            method: "POST",
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        // Перенаправляем пользователя
        alert("Вы успешно вошли!");

        window.location.href = "index.html";

    } catch (error) {

        alert(error.message);

    }
}

// Обработка формы
document.getElementById("loginForm").addEventListener("submit", function(event) {

    event.preventDefault();

    login();

});
