/* Cozinha dos Ancestrais — IDs das ferramentas de medição e anúncios.
   Preencha só o que você já criou; campo vazio = ferramenta desligada.
   O mesmo arquivo vale para a página de vendas e para o blog. Veja GUIA-RASTREAMENTO-E-SEO.md. */
window.RASTREIO = {
  // Google Tag Manager (GTM-XXXXXXX). Se usar o GTM, configure o GA4 e o Google Ads dentro dele
  // e deixe ga4/google_ads vazios aqui, para não contar tudo em dobro.
  gtm: "",

  // Google Analytics 4 direto, sem GTM (G-XXXXXXXXXX).
  ga4: "G-050C3F0GF7",

  // Google Ads (AW-XXXXXXXXXX) e o rótulo da conversão "início de checkout" (ex.: "AbCdEfGh123").
  google_ads: "",
  google_ads_rotulo_checkout: "",

  // Meta (Facebook/Instagram) Pixel — já existia na página.
  meta_pixel: "4050515618589980",

  // TikTok Pixel (ID com letras e números).
  tiktok_pixel: "",

  // Pinterest Tag (número).
  pinterest_tag: "",

  // Microsoft Clarity: mapa de calor e gravação de sessões, grátis (ID de ~10 letras).
  clarity: "",

  // "concedido": mede desde a 1ª visita e mostra um aviso com opção de recusar.
  // "negado": só mede depois que a pessoa clicar em Aceitar (mais restritivo, perde dados).
  consentimento_padrao: "concedido"
};
