// إشعار بسيط عند إضافة منتج للسلة
document.addEventListener("DOMContentLoaded", function () {

    let buttons = document.querySelectorAll(".btn");

    buttons.forEach(btn => {
        btn.addEventListener("click", function () {
            alert("تم إضافة المنتج إلى السلة 🛒");
        });
    });

});