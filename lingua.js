// Guarda a língua escolhida no menu (EN PT ES); ela passa a valer mais que a do navegador
document.querySelectorAll('[data-lingua]').forEach(function (a) {
  a.addEventListener('click', function () {
    try { localStorage.setItem('lingua', a.dataset.lingua); } catch (erro) {}
    a.href = a.href.split('#')[0] + location.hash;
  });
});
