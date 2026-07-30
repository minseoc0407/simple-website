document.addEventListener("DOMContentLoaded", 
  function () {
    const form = document.querySelector(".delete-form");
      if (!form) return;

    form.addEventListener("submit", function (e) {
      if (!confirm("정말 삭제하시겠습니까? 댓글도 함께 삭제됩니다.")) {
      e.preventDefault();
    }
  });
});