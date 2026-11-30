
import { api, getMe } from "./api.js";

// Получаем текущего пользователя
const user = await getMe();

// Получаем элементы страницы
const listingsBlock = document.getElementById("listings");
const loginLink = document.getElementById("loginLink");
const logoutLink = document.getElementById("logoutLink");

// Показываем нужную кнопку авторизации
if (user) {
    loginLink.hidden = true;
    logoutLink.hidden = false;
}

// Выход из аккаунта
logoutLink.addEventListener("click", async function(event) {

    event.preventDefault();

    try {

        await api("/auth/logout", {
            method: "POST"
        });

        alert("Вы вышли из аккаунта!");

        window.location.reload();

    } catch (error) {

        alert(error.message);

    }

});

// Загружаем объявления
async function loadListings() {

    try {

        // Получаем значения фильтров
        const category = document.getElementById("category").value;
        const city = document.getElementById("city").value;
        const search = document.getElementById("search").value;

        // Формируем параметры запроса
        const params = new URLSearchParams();

        if (category) params.append("category", category);
        if (city) params.append("city", city);
        if (search) params.append("q", search);

        // Отправляем GET-запрос
        const listings = await api("/listings/?" + params.toString());

        // Очищаем список
        listingsBlock.innerHTML = "";

        // Перебираем объявления
        listings.forEach(function(item) {

            const card = document.createElement("div");

            card.className = "card";

            // Проверяем владельца объявления
            const isOwner = user && user.id === item.owner_id;
            const isAdmin = user && user.role === "admin";

            card.innerHTML = `
                <img
                    src="${item.image_url || "https://placehold.co/400x250?text=No+Image"}"
                    alt="Фото объявления"
                >

                <div class="card-content">

                    <h3>${item.title}</h3>

                    <p class="price">${item.price} ₽</p>

                    <p class="card-info">
                        ${item.city} · ${item.category}
                    </p>

                    ${item.is_sold ? '<span class="sold">Продано</span>' : ""}

                    ${(isOwner || isAdmin) ? `
                        <div class="card-buttons">

                            <button class="editBtn">
                                Редактировать
                            </button>

                            <button class="deleteBtn btn-danger">
                                Удалить
                            </button>

                            <button class="soldBtn btn-secondary">
                                ${item.is_sold ? "Вернуть в продажу" : "Продано"}
                            </button>

                        </div>
                    ` : ""}

                </div>
            `;

            // Редактирование объявления
            if (isOwner || isAdmin) {

                card.querySelector(".editBtn").addEventListener("click", function() {

                    window.location.href = `edit.html?id=${item.id}`;

                });

                // Удаление объявления
                card.querySelector(".deleteBtn").addEventListener("click", async function() {

                    if (!confirm("Удалить объявление?")) {
                        return;
                    }

                    try {

                        await api(`/listings/${item.id}`, {
                            method: "DELETE"
                        });

                        alert("Объявление удалено!");

                        loadListings();

                    } catch (error) {

                        alert(error.message);

                    }

                });

                // Изменение статуса объявления
                card.querySelector(".soldBtn").addEventListener("click", async function() {

                    try {

                        await api(`/listings/${item.id}/sold`, {
                            method: "PATCH"
                        });

                        alert("Статус объявления изменён!");

                        loadListings();

                    } catch (error) {

                        alert(error.message);

                    }

                });

            }

            listingsBlock.appendChild(card);

        });

    } catch (error) {

        alert(error.message);

    }

}

// Кнопка поиска
document.getElementById("filterBtn").addEventListener("click", function() {

    loadListings();

});

// Загружаем объявления при открытии страницы
loadListings();
