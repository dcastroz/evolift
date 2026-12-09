document.addEventListener('submit', function (event) {
    const mensagem = event.target.dataset.confirm;
    if (mensagem && !window.confirm(mensagem)) event.preventDefault();
});
document.addEventListener('click', function (event) {
    if (event.target.closest('[data-print]')) window.print();
});
