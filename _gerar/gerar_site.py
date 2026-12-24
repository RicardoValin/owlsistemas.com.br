"""Gera o site em três línguas: inglês na raiz (padrão), português em /pt/ e espanhol em /es/.

Uso:  python _gerar/gerar_site.py [pasta do OwlGames] [--so-html]

- Página inicial: editar _gerar/inicio.html (textos como {{português||inglês||espanhol}}), nunca os index.html.
- Jogos: editar jogos.py, nesta pasta. As imagens vêm de <Jogo>/Art/Loja (telas pt/en/es e destaque).
- Quem abre um endereço em inglês com o navegador em português ou espanhol vai para a página na sua língua;
  a língua escolhida no menu (EN PT ES) fica guardada no navegador e vale mais.
A pasta começa com "_", então o GitHub Pages não publica estes arquivos no site.
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from html import escape as e
from pathlib import Path

from jogos import JOGOS, FAMILIA

SITE = Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith('--')]
OWLGAMES = Path(args[0]) if args else SITE.parent / 'OwlGames'
URL = 'https://owlsistemas.com.br/'
LINGUAS = ['pt', 'en', 'es']                      # ordem dos textos
PASTA = {'en': '', 'pt': 'pt/', 'es': 'es/'}
HTML = {'en': 'en', 'pt': 'pt-BR', 'es': 'es'}
NOME = {'en': 'English', 'pt': 'Português', 'es': 'Español'}


class Pagina:
    """Uma página (ex.: 'games/owlies-phone/') numa língua."""
    def __init__(self, caminho, lingua):
        self.caminho, self.l = caminho, lingua
        self.local = PASTA[lingua] + caminho
        self.raiz = '../' * self.local.count('/')      # arquivos comuns (imagens, estilos)
        self.casa = '../' * caminho.count('/')         # página inicial na mesma língua
        self.url = URL + self.local

    def t(self, *textos):
        """t(pt, en, es) ou t((pt, en, es))"""
        if len(textos) == 1: textos = textos[0]
        assert len(textos) == 3, textos
        return textos[LINGUAS.index(self.l)]

    def outra(self, lingua): return (self.raiz + PASTA[lingua] + self.caminho) or './'

    def cabeca(self):
        x = f'<link rel="canonical" href="{self.url}">\n'
        x += ''.join(f'<link rel="alternate" hreflang="{HTML[l]}" href="{URL}{PASTA[l]}{self.caminho}">\n' for l in ('en', 'pt', 'es'))
        x += f'<link rel="alternate" hreflang="x-default" href="{URL}{self.caminho}">'
        if self.l == 'en':
            x += ('\n<script>\n  // Língua: a escolhida no menu; senão a do navegador; senão inglês\n  (function () {\n    var l;\n'
                  "    try { l = localStorage.getItem('lingua'); } catch (erro) {}\n"
                  "    if (!l) {\n      var n = navigator.languages || [navigator.language || ''];\n"
                  "      for (var i = 0; i < n.length && !l; i++) if (/^(pt|es|en)\\b/i.test(n[i])) l = n[i].slice(0, 2).toLowerCase();\n    }\n"
                  f"    var p = {{ pt: '{self.outra('pt')}', es: '{self.outra('es')}' }}[l];\n"
                  "    if (p) location.replace(p + location.search + location.hash);\n  })();\n</script>")
        return x

    def seletor(self):
        return '<li class="linguas">' + ''.join(
            f'<a href="{self.outra(l)}" lang="{HTML[l]}" hreflang="{HTML[l]}" data-lingua="{l}" aria-label="{NOME[l]}"'
            f'{" aria-current=" + chr(34) + "true" + chr(34) if l == self.l else ""}>{l.upper()}</a>' for l in ('en', 'pt', 'es')) + '</li>'

    def grava(self, texto):
        p = SITE / self.local / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(texto.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8'))


def inicio(p):
    s = (SITE / '_gerar' / 'inicio.html').read_text(encoding='utf-8')
    s = s.replace('{{RAIZ}}', p.raiz).replace('{{LINGUAS_HEAD}}', p.cabeca()).replace('{{SELETOR}}', p.seletor())
    s = re.sub(r'\{\{(.*?)\}\}', lambda m: p.t(m[1].split('||')), s, flags=re.S)
    assert '||' not in s.split('<script')[0]
    p.grava(s)


def moldura(p, titulo, descricao, capa, tema, corpo):
    t, r, c = p.t, p.raiz, p.casa
    return f'''<!DOCTYPE html>
<html lang="{HTML[p.l]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
{p.cabeca()}
<meta property="og:type" content="website">
<meta property="og:site_name" content="OWL Sistemas">
<meta property="og:locale" content="{t('pt_BR', 'en_US', 'es_419')}">
<meta property="og:url" content="{p.url}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}">
<meta property="og:image" content="{URL}games/{capa}/compartilhar.jpg">
<meta property="og:image:width" content="1024">
<meta property="og:image:height" content="500">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{r}owl-icone.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Inter:wght@400;500;600&family=Space+Grotesk:wght@600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}games/games.css">
</head>
<body class="tema-{tema}">

<header class="topo">
  <a class="marca" href="{c}"><img src="{r}owl-icone.png" alt="" width="38" height="38"><span>OWL <em>SISTEMAS</em></span></a>
  <nav id="menu">
    <button class="menu-botao" type="button" aria-label="{t('Abrir menu', 'Open menu', 'Abrir menú')}" data-fechar="{t('Fechar menu', 'Close menu', 'Cerrar menú')}" aria-expanded="false" aria-controls="menu-links">&#9776;</button>
    <ul id="menu-links">
      <li><a href="{c}#sobre">{t('Sobre', 'About', 'Nosotros')}</a></li>
      <li><a href="{c}#servicos">{t('Serviços', 'Services', 'Servicios')}</a></li>
      <li><a href="{c}#processo">{t('Processo', 'Process', 'Proceso')}</a></li>
      <li><a href="{c}games/" class="ativo">{t('Jogos', 'Games', 'Juegos')}</a></li>
      <li><a href="{c}#contato">{t('Contato', 'Contact', 'Contacto')}</a></li>
      {p.seletor()}
    </ul>
  </nav>
</header>

<main>
{corpo}</main>

<footer class="rodape">
  <span>© 2026 OWL Sistemas. {t('Todos os direitos reservados.', 'All rights reserved.', 'Todos los derechos reservados.')}</span>
  <span><a href="{c}games/">{t('Todos os jogos', 'All games', 'Todos los juegos')}</a> · <a href="{c}#contato">{t('Contato', 'Contact', 'Contacto')}</a></span>
</footer>
<script src="{r}lingua.js"></script>
<script src="{r}games/games.js"></script>
</body>
</html>
'''


def botao(p, j):
    return (f'<a class="baixar" href="https://play.google.com/store/apps/details?id=com.owlgames.{j["id"]}" target="_blank" rel="noopener">'
            '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M4 20h16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            + p.t('Baixar no Google Play', 'Get it on Google Play', 'Descargar en Google Play') + '</a>')


def tamanho(j):
    c = j.get('corte', (0, 0, 1080, 1920))
    return 720, round((c[3] - c[1]) * 720 / (c[2] - c[0]))


def imagens(j):
    from PIL import Image
    d = SITE / 'games' / j['slug']
    d.mkdir(parents=True, exist_ok=True)
    a = OWLGAMES / j['pasta'] / 'Art' / 'Loja'
    capa = Image.open(a / 'destaque_1024x500.png').convert('RGB')
    capa.save(d / 'capa.webp', quality=86, method=5)
    capa.save(d / 'compartilhar.jpg', quality=84, optimize=True)
    for l in LINGUAS:
        telas = sorted((a / 'prints' / l).glob('*.png'))
        assert len(telas) == len(j['telas']), (j['slug'], l)
        for n, f in enumerate(telas, 1):
            i = Image.open(f).convert('RGB').crop(j.get('corte', (0, 0, 1080, 1920)))
            i.resize(tamanho(j), Image.LANCZOS).save(d / f'tela-{n}-{l}.webp', quality=82, method=5)


def jogo(j, l):
    p = Pagina(f'games/{j["slug"]}/', l)
    t = lambda *x: e(p.t(*x))
    g, (w, h) = f'{p.raiz}games/', tamanho(j)
    x = f'''<section class="abertura">
  <div class="miolo abertura-grade">
    <img class="capa" src="{g}{j['slug']}/capa.webp" alt="{e(j['nome'])}" width="1024" height="500">
    <div class="abertura-texto">
      <h1>{e(j['nome'])}</h1>
      <p class="frase">{t(j['frase'])}</p>
      <p>{t(j['texto'])}</p>
      {botao(p, j)}
      <p class="ficha">{t('Gratuito, com anúncios. Para Android 7.0 ou mais novo.', 'Free, with ads. For Android 7.0 or newer.', 'Gratuito, con anuncios. Para Android 7.0 o más nuevo.')}</p>
    </div>
  </div>
</section>

<section class="miolo" aria-labelledby="t-telas">
  <h2 id="t-telas">{t('Veja o jogo por dentro', 'Take a look inside', 'Mira el juego por dentro')}</h2>
  <div class="telas" tabindex="0" role="group" aria-label="{t('Telas do jogo', 'Game screenshots', 'Pantallas del juego')}" data-anterior="{t('Tela anterior', 'Previous screenshot', 'Pantalla anterior')}" data-proxima="{t('Próxima tela', 'Next screenshot', 'Pantalla siguiente')}" data-fechar="{t('Fechar', 'Close', 'Cerrar')}">
'''
    for n, tela in enumerate(j['telas'], 1):
        u = f'{g}{j["slug"]}/tela-{n}-{l}.webp'
        x += f'    <a href="{u}"><img src="{u}" alt="{t(tela)}" width="{w}" height="{h}" loading="lazy"></a>\n'
    x += '  </div>\n</section>\n\n<section class="miolo destaques">\n'
    for a, b in j['destaques']: x += f'  <div>\n    <h3>{t(a)}</h3>\n    <p>{t(b)}</p>\n  </div>\n'
    x += '</section>\n\n<section class="miolo">\n'
    for a, itens in j['listas']:
        assert len({len(i.split(', ')) for i in itens}) == 1, itens
        x += f'  <h2>{t(a)}</h2>\n  <ul class="itens">\n' + ''.join(f'    <li>{e(i)}</li>\n' for i in p.t(itens).split(', ')) + '  </ul>\n'
    x += f'''</section>

<section class="miolo">
  <div class="pais">
    <div>
      <h2>{t('Para os pais', 'For parents', 'Para los padres')}</h2>
      <ul>
'''
    x += ''.join(f'        <li>{t(f)}</li>\n' for f in j['familia'] + FAMILIA)
    x += f'''      </ul>
    </div>
    <div>
      <h3>{t('Sobre os anúncios', 'About the ads', 'Sobre los anuncios')}</h3>
      <p>{t('O jogo é gratuito e mostra anúncios adequados para crianças.', 'The game is free and shows kid-appropriate ads.', 'El juego es gratuito y muestra anuncios aptos para niños.')} {t(j['anuncios'])} {t('Não há compras no jogo.', 'There are no in-app purchases.', 'No hay compras en el juego.')}</p>
      <p><a href="https://owlsistemas.github.io/{j['id']}/privacy.html#{l}">{t('Política de privacidade', 'Privacy policy', 'Política de privacidad')}</a></p>
    </div>
  </div>
</section>

<section class="miolo chamada">
  <img src="{g}{j['id']}.png" alt="" width="112" height="112" loading="lazy">
  <h2>{t('Vamos brincar com a Owlie?', 'Ready to play with Owlie?', '¿Jugamos con Owlie?')}</h2>
  {botao(p, j)}
</section>

<section class="miolo">
  <h2>{t('Outros jogos da Owlie', 'More Owlie games', 'Otros juegos de Owlie')}</h2>
  <div class="outros">
'''
    for o in JOGOS:
        if o is not j:
            x += f'    <a href="../{o["slug"]}/"><img src="{g}{o["id"]}.png" alt="" width="96" height="96" loading="lazy"><span>{e(o["nome"])}</span></a>\n'
    p.grava(moldura(p, f"{j['nome']}: {p.t(j['frase'])}", p.t(j['texto']), j['slug'], j['tema'], x + '  </div>\n</section>\n'))


def indice(l):
    p = Pagina('games/', l)
    t = lambda *x: e(p.t(*x))
    x = f'''<section class="miolo indice-abertura">
  <h1>{t('Os jogos da coruja Owlie', 'The Owlie the owl games', 'Los juegos de la lechuza Owlie')}</h1>
  <p>{t('Jogos infantis para brincar com calma, sem tempo e sem perder. São gratuitos, com anúncios, e estão no Google Play em português, inglês e espanhol.',
        'Calm games for kids, with no timers and no losing. They are free, with ads, and available on Google Play in English, Portuguese and Spanish.',
        'Juegos infantiles para jugar con calma, sin tiempo y sin perder. Son gratuitos, con anuncios, y están en Google Play en español, inglés y portugués.')}</p>
</section>

<section class="miolo estante">
'''
    for n, j in enumerate(JOGOS):
        x += f'''  <article class="tema-{j['tema']}">
    <a class="estante-capa" href="{j['slug']}/" tabindex="-1" aria-hidden="true"><img src="{p.raiz}games/{j['slug']}/capa.webp" alt="" width="1024" height="500"{' loading="lazy"' if n > 2 else ''}></a>
    <div>
      <h2><a href="{j['slug']}/">{e(j['nome'])}</a></h2>
      <p>{t(j['frase'])}.</p>
      <div class="acoes">{botao(p, j)}<a class="conhecer" href="{j['slug']}/">{t('Conhecer o jogo', 'See the game', 'Conocer el juego')}</a></div>
    </div>
  </article>
'''
    p.grava(moldura(p, p.t('Jogos da Owlie para crianças | OWL Sistemas', 'Owlie games for kids | OWL Sistemas', 'Juegos de Owlie para niños | OWL Sistemas'),
        p.t('Jogos infantis gratuitos para Android com a coruja Owlie: brinquedos, cozinha, pintura, slime, banho nos bichinhos e um celular de brincar.',
            'Free Android games for kids with Owlie the owl: fidget toys, cooking, coloring, slime, pet care and a toy phone.',
            'Juegos infantiles gratuitos para Android con la lechuza Owlie: juguetes, cocina, dibujos, slime, baño de mascotas y un teléfono de juguete.'),
        JOGOS[0]['slug'], 'indice', x + '</section>\n'))


if __name__ == '__main__':
    if '--so-html' not in sys.argv:
        with ThreadPoolExecutor(5) as ex: list(ex.map(imagens, JOGOS))
    for l in LINGUAS:
        inicio(Pagina('', l))
        indice(l)
        for j in JOGOS: jogo(j, l)
    print('ok:', len(LINGUAS) * (len(JOGOS) + 2), 'páginas')
