// Menu do celular
var menu = document.getElementById('menu');
var botao = menu.querySelector('.menu-botao');
var abrir = botao.getAttribute('aria-label');
botao.addEventListener('click', function () {
  var aberto = menu.classList.toggle('open');
  botao.setAttribute('aria-expanded', aberto);
  botao.setAttribute('aria-label', aberto ? botao.dataset.fechar : abrir);
});

// Telas do jogo ampliadas (sem JavaScript, o link abre a imagem)
var telas = Array.from(document.querySelectorAll('.telas a'));
if (telas.length && window.HTMLDialogElement) {
  var atual = 0;
  var grupo = document.querySelector('.telas');
  var janela = document.createElement('dialog');
  janela.className = 'ampliada';
  janela.setAttribute('aria-label', grupo.getAttribute('aria-label'));
  janela.innerHTML = '<img alt=""><p aria-live="polite"></p>' +
    '<button class="antes" type="button" aria-label="' + grupo.dataset.anterior + '">&#8249;</button>' +
    '<button class="depois" type="button" aria-label="' + grupo.dataset.proxima + '">&#8250;</button>' +
    '<button class="fechar" type="button" aria-label="' + grupo.dataset.fechar + '">&#215;</button>';
  document.body.appendChild(janela);
  var mostrar = function (n) {
    atual = (n + telas.length) % telas.length;
    var legenda = telas[atual].querySelector('img').alt;
    janela.querySelector('img').src = telas[atual].href;
    janela.querySelector('img').alt = legenda;
    janela.querySelector('p').textContent = legenda;
  };
  telas.forEach(function (a, n) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      mostrar(n);
      janela.showModal();
    });
  });
  janela.querySelector('.antes').addEventListener('click', function () { mostrar(atual - 1); });
  janela.querySelector('.depois').addEventListener('click', function () { mostrar(atual + 1); });
  janela.querySelector('.fechar').addEventListener('click', function () { janela.close(); });
  janela.addEventListener('click', function (ev) { if (ev.target === janela) janela.close(); });
  janela.addEventListener('keydown', function (ev) {
    if (ev.key === 'ArrowLeft') mostrar(atual - 1);
    if (ev.key === 'ArrowRight') mostrar(atual + 1);
  });
}
