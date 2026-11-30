
import { api } from "./api.js";

// Загружаем мои объявления
async function loadMyListings() {

    try {

        // Получаем объявления пользователя
        const listings = await api("/listings/my");

        const listingsBlock = document.getElementById("listings");

        listingsBlock.innerHTML = "";

        // Перебираем объявления
        listings.forEach(function(item) {

            const card = document.createElement("div");

            card.className = "card";

            card.innerHTML = `
                <img src="${item.image_url || "https://placehold.co/400x250?text=No+Image"}">

                <div class="card-content">

                    <h3>${item.title}</h3>

                    <p class="price">${item.price} ₽</p>

                    <p class="card-info">
                        ${item.city} · ${item.category}
                    </p>

                    ${item.is_sold ? '<span class="sold">Продано</span>' : ""}

                    <div class="card-buttons">

                        <button class="editBtn">
                            Редактировать
                        </button>

                        <button class="deleteBtn btn-danger">
                            Удалить
                        </button>

                    </div>

                </div>
            `;

            // Переход к редактированию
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

                    loadMyListings();

                } catch (error) {

                    alert(error.message);

                }

            });

            listingsBlock.appendChild(card);

        });

    } catch (error) {

        alert(error.message);

        if (error.message) {
            window.location.href = "login.html";
        }

    }
}

// Загружаем объявления при открытии страницы
loadMyListings();
