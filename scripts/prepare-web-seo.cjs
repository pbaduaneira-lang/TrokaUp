const fs = require('node:fs');
const path = require('node:path');

const dist = path.resolve(__dirname, '../dist');
const origin = 'https://www.trokaup.com.br';
const image = `${origin}/trokaup-social.png`;
const pages = {
  'index.html': {
    route: '/',
    title: 'TrokaUp | Troque produtos sem dinheiro na sua região',
    description: 'Troque produtos, eletrônicos, instrumentos e outros itens com pessoas da sua região. Combine trocas diretas e gratuitas pelo TrokaUp.',
    structuredData: {
      '@context': 'https://schema.org',
      '@type': 'WebSite',
      name: 'TrokaUp',
      url: `${origin}/`,
      inLanguage: 'pt-BR',
    },
  },
  'privacy.html': {
    route: '/privacy',
    title: 'Política de Privacidade | TrokaUp',
    description: 'Consulte a Política de Privacidade do TrokaUp e saiba como seus dados são coletados, usados e protegidos na plataforma de trocas.',
    structuredData: {
      '@context': 'https://schema.org',
      '@type': 'WebPage',
      name: 'Política de Privacidade do TrokaUp',
      url: `${origin}/privacy`,
      inLanguage: 'pt-BR',
      isPartOf: { '@type': 'WebSite', name: 'TrokaUp', url: `${origin}/` },
    },
  },
};

const escapeHtml = (value) => value.replace(/[&<">]/g, (char) => (
  { '&': '&amp;', '<': '&lt;', '"': '&quot;', '>': '&gt;' }[char]
));

for (const file of Object.keys(pages)) {
  if (!fs.existsSync(path.join(dist, file))) {
    throw new Error(`Página pública ausente na exportação web: ${file}`);
  }
}

for (const file of fs.readdirSync(dist, { recursive: true })) {
  if (!file.endsWith('.html')) continue;

  const filename = path.join(dist, file);
  let html = fs.readFileSync(filename, 'utf8');
  const page = Object.hasOwn(pages, file) ? pages[file] : undefined;
  html = html.replace(/<html\b([^>]*)>/i, (_, attrs) => (
    `<html${attrs.replace(/\s+lang="[^"]*"/i, '')} lang="pt-BR">`
  ));
  if (!page) {
    const title = {
      'feed.html': 'Anúncios de troca | TrokaUp',
      'explore.html': 'Minhas conversas | TrokaUp',
      'profile.html': 'Perfil | TrokaUp',
      'publish.html': 'Publicar anúncio | TrokaUp',
      'chat.html': 'Chat | TrokaUp',
    }[path.basename(file)];
    const tags = ['<meta name="robots" content="noindex">'];
    if (title) {
      html = html.replace(/<title\b[^>]*>[\s\S]*?<\/title>/i, '');
      tags.push(`<title>${escapeHtml(title)}</title>`);
    }
    fs.writeFileSync(filename, html.replace('</head>', () => `${tags.join('')}</head>`));
    continue;
  }

  const url = origin + page.route;
  const openGraph = {
    'og:type': 'website',
    'og:locale': 'pt_BR',
    'og:site_name': 'TrokaUp',
    'og:title': page.title,
    'og:description': page.description,
    'og:url': url,
    'og:image': image,
    'og:image:alt': 'Logotipo do TrokaUp',
  };
  const tags = [
    `<title>${escapeHtml(page.title)}</title>`,
    `<meta name="description" content="${escapeHtml(page.description)}">`,
    `<link rel="canonical" href="${url}">`,
    ...Object.entries(openGraph).map(([key, value]) => (
      `<meta property="${key}" content="${escapeHtml(value)}">`
    )),
    `<script type="application/ld+json">${JSON.stringify(page.structuredData)}</script>`,
  ];
  html = html.replace(/<title\b[^>]*>[\s\S]*?<\/title>/i, '');
  fs.writeFileSync(filename, html.replace('</head>', () => `${tags.join('\n')}\n</head>`));
}

fs.copyFileSync(path.resolve(__dirname, '../assets/images/playstore_icon_512.png'), path.join(dist, 'trokaup-social.png'));

const urls = Object.values(pages).map(({ route }) => `  <url><loc>${origin}${route}</loc></url>`);
fs.writeFileSync(path.join(dist, 'sitemap.xml'), [
  '<?xml version="1.0" encoding="UTF-8"?>',
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
  ...urls,
  '</urlset>',
  '',
].join('\n'));
fs.writeFileSync(path.join(dist, 'robots.txt'), `User-agent: *\nAllow: /\nSitemap: ${origin}/sitemap.xml\n`);
