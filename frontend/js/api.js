
const API_URL = "";

// Функция для запросов к серверу
async function api(url, options = {}) {
    const response = await fetch(API_URL + url, {
        ...options,
        credentials: "include",
        headers: {
            "Content-Type": "application/json"
        }
    });

    const data = response.status === 204
        ? null
        : await response.json();

    if (!response.ok) {
        throw new Error(data?.detail || "Ошибка сервера");
    }

    return data;
}

// Получаем текущего пользователя
async function getMe() {
    try {
        return await api("/auth/me");
    } catch (error) {
        return null;
    }
}

export { api, getMe };
