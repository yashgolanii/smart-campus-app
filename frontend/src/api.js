const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export const createItem = async (formData) => {
    const res = await fetch(`${API_URL}/items/`, {
        method: "POST",
        body: formData // Browser will automatically set multipart/form-data with bounds
    });
    if (!res.ok) throw new Error("Failed to create item");
    return res.json();
};

export const getAdminItems = async () => {
    const res = await fetch(`${API_URL}/admin/items`);
    if (!res.ok) throw new Error("Failed to fetch items");
    return res.json();
};

export const getMatches = async (itemId) => {
    const res = await fetch(`${API_URL}/matches/${itemId}`);
    if (!res.ok) throw new Error("Failed to fetch matches");
    return res.json();
};
