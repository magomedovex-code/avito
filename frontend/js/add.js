
import { api } from "./api.js";

// Добавление объявления
async function addListing() {

    // Получаем данные формы
    const title = document.getElementById("title").value;
    const description = document.getElementById("description").value;
    const price = Number(document.getElementById("price").value);
    const category = document.getElementById("category").value;
    const city = document.getElementById("city").value;
    const image_url = document.getElementById("image_url").value;

    try {

        // Отправляем объявление на сервер
        const response = await api("/listings/", {
            method: "POST",
            body: JSON.stringify({
                title: title,
                description: description,
                price: price,
                category: category,
                city: city,
                image_url: image_url || null
            })
        });

        // Проверяем результат
        alert("Объявление успешно добавлено!");

        window.location.href = "index.html";

    } catch (error) {

        alert(error.message);

    }
}

// Обработка формы
document.getElementById("addForm").addEventListener("submit", function(event) {

    event.preventDefault();

    addListing();

});
