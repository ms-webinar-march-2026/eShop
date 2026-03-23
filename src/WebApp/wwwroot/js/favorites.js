window.getFavorites = function (userId) {
    const raw = localStorage.getItem('favorites_' + userId);
    if (!raw) return [];
    try {
        return JSON.parse(raw);
    } catch {
        return [];
    }
};

window.setFavorites = function (userId, ids) {
    localStorage.setItem('favorites_' + userId, JSON.stringify(ids));
};
