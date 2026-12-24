// Mobile menu
const menu = document.getElementById("menu");
menu.addEventListener("click", () => {
  const open = document.getElementById("nav").classList.toggle("open");
  menu.setAttribute("aria-expanded", open);
});
// Apply category and sort as soon as they change
document.querySelectorAll("[data-auto]").forEach(el => el.addEventListener("change", () => el.form.requestSubmit()));
