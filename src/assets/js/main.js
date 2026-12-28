const nav = document.querySelector(".nav");
const burger = document.querySelector(".burger");

const onScroll = () => nav.classList.toggle("scrolled", scrollY > 10);
addEventListener("scroll", onScroll, { passive: true });
onScroll();

const setMenu = (open) => {
  nav.classList.toggle("open", open);
  burger.setAttribute("aria-expanded", open);
};
burger.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
addEventListener("keydown", (e) => e.key === "Escape" && setMenu(false));

/* Reveal blocks as they enter the screen */
const reveal = new IntersectionObserver((entries) => {
  entries.filter((e) => e.isIntersecting).forEach((e, i) => {
    e.target.style.transitionDelay = `${Math.min(i, 6) * 70}ms`;
    e.target.classList.add("in");
    reveal.unobserve(e.target);
    setTimeout(() => (e.target.style.transitionDelay = ""), 1200);
  });
}, { threshold: 0.1 });
document.querySelectorAll(".reveal").forEach((el) => reveal.observe(el));
