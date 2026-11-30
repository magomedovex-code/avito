
import { api } from "./api.js";

// Регистрация пользователя
async function register() {

    // Получаем данные формы
    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {

        // Отправляем запрос на сервер
        const response = await api("/auth/register", {
            method: "POST",
            body: JSON.stringify({
                name: name,
                email: email,
                password: password
            })
        });

        // Сообщаем об успешной регистрации
        alert("Регистрация прошла успешно!");

        window.location.href = "login.html";

    } catch (error) {

        alert(error.message);

    }
}

// Обработка формы
document.getElementById("registerForm").addEventListener("submit", function(event) {

    event.preventDefault();

    register();

});
